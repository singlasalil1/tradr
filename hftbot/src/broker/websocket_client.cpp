#include "broker/websocket_client.hpp"
#include <nlohmann/json.hpp>
#include <iostream>

using json = nlohmann::json;

namespace hftbot {

WebSocketClientWrapper::WebSocketClientWrapper() {
    // Initialize ASIO
    m_client.clear_access_channels(websocketpp::log::alevel::all);
    m_client.clear_error_channels(websocketpp::log::elevel::all);
    
    // Initialize ASIO
    m_client.init_asio();
    
    // Register our handlers
    m_client.set_open_handler([this](auto hdl) { on_open(&m_client, hdl); });
    m_client.set_fail_handler([this](auto hdl) { on_fail(&m_client, hdl); });
    m_client.set_close_handler([this](auto hdl) { on_close(&m_client, hdl); });
    m_client.set_message_handler([this](auto hdl, auto msg) { 
        on_message(&m_client, hdl, msg); 
    });
    
    // Set TLS handshake timeout to 10 seconds
    m_client.set_tls_init_handler([](websocketpp::connection_hdl) {
        return websocketpp::lib::make_shared<boost::asio::ssl::context>(
            boost::asio::ssl::context::tlsv12_client);
    });
}

WebSocketClientWrapper::~WebSocketClientWrapper() {
    disconnect();
}

void WebSocketClientWrapper::connect(
    const std::string& uri,
    const std::string& api_key,
    const std::string& access_token,
    const std::vector<uint32_t>& tokens) {
    
    if (m_running) {
        throw std::runtime_error("WebSocket client is already running");
    }
    
    m_api_key = api_key;
    m_access_token = access_token;
    m_subscribed_tokens = tokens;
    
    try {
        // Start the ASIO io_service run loop
        m_running = true;
        m_io_thread = std::make_unique<std::thread>([this, uri]() {
            try {
                websocketpp::lib::error_code ec;
                auto con = m_client.get_connection(uri, ec);
                
                if (ec) {
                    std::cerr << "Connection error: " << ec.message() << std::endl;
                    if (m_on_error_cb) {
                        m_on_error_cb("Connection error: " + ec.message());
                    }
                    return;
                }
                
                m_client.connect(con);
                m_client.run();
            } catch (const std::exception& e) {
                std::cerr << "WebSocket error: " << e.what() << std::endl;
                if (m_on_error_cb) {
                    m_on_error_cb(std::string("WebSocket error: ") + e.what());
                }
            }
        });
        
    } catch (const std::exception& e) {
        m_running = false;
        throw std::runtime_error(std::string("Failed to start WebSocket client: ") + e.what());
    }
}

void WebSocketClientWrapper::disconnect() {
    if (!m_running) return;
    
    m_running = false;
    
    try {
        // Close the connection
        if (!m_connection_hdl.expired()) {
            m_client.close(m_connection_hdl, websocketpp::close::status::going_away, "");
        }
        
        // Stop the client
        m_client.stop();
        
        // Wait for the IO thread to finish
        if (m_io_thread && m_io_thread->joinable()) {
            m_io_thread->join();
        }
        
    } catch (const std::exception& e) {
        std::cerr << "Error during WebSocket disconnect: " << e.what() << std::endl;
    }
}

bool WebSocketClientWrapper::is_connected() const {
    std::lock_guard<std::mutex> lock(m_mutex);
    return m_connected;
}

void WebSocketClientWrapper::set_on_tick_callback(OnTickCallback callback) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_on_tick_cb = std::move(callback);
}

void WebSocketClientWrapper::set_on_connect_callback(OnConnectCallback callback) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_on_connect_cb = std::move(callback);
}

void WebSocketClientWrapper::set_on_close_callback(OnCloseCallback callback) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_on_close_cb = std::move(callback);
}

void WebSocketClientWrapper::set_on_error_callback(OnErrorCallback callback) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_on_error_cb = std::move(callback);
}

void WebSocketClientWrapper::subscribe(const std::vector<uint32_t>& tokens) {
    std::lock_guard<std::mutex> lock(m_mutex);
    
    // Add new tokens to our list
    for (const auto& token : tokens) {
        if (std::find(m_subscribed_tokens.begin(), m_subscribed_tokens.end(), token) == 
            m_subscribed_tokens.end()) {
            m_subscribed_tokens.push_back(token);
        }
    }
    
    // Send subscription message
    if (m_connected) {
        json msg = {
            {"a", "subscribe"},  // action
            {"v", tokens},       // values (tokens)
            {"m", m_mode}        // mode
        };
        send_message(msg.dump());
    }
}

void WebSocketClientWrapper::unsubscribe(const std::vector<uint32_t>& tokens) {
    std::lock_guard<std::mutex> lock(m_mutex);
    
    // Remove tokens from our list
    for (const auto& token : tokens) {
        m_subscribed_tokens.erase(
            std::remove(m_subscribed_tokens.begin(), m_subscribed_tokens.end(), token),
            m_subscribed_tokens.end()
        );
    }
    
    // Send unsubscription message
    if (m_connected) {
        json msg = {
            {"a", "unsubscribe"},  // action
            {"v", tokens}          // values (tokens)
        };
        send_message(msg.dump());
    }
}

void WebSocketClientWrapper::set_mode(const std::string& mode) {
    std::lock_guard<std::mutex> lock(m_mutex);
    
    if (mode != "full" && mode != "quote" && mode != "ltp") {
        throw std::invalid_argument("Invalid mode. Must be one of: full, quote, ltp");
    }
    
    m_mode = mode;
    
    // If connected, update the subscription with new mode
    if (m_connected && !m_subscribed_tokens.empty()) {
        json msg = {
            {"a", "mode"},       // action
            {"v", m_mode}        // mode
        };
        send_message(msg.dump());
    }
}

void WebSocketClientWrapper::on_open(WebSocketClient* c, WebSocketConnectionHandle hdl) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_connection_hdl = hdl;
    m_connected = true;
    
    // Send authentication message
    json auth_msg = {
        {"a", "authenticate"},
        {"api_key", m_api_key},
        {"access_token", m_access_token}
    };
    
    try {
        c->send(hdl, auth_msg.dump(), websocketpp::frame::opcode::text);
        
        // If we have tokens to subscribe to, send subscription
        if (!m_subscribed_tokens.empty()) {
            json sub_msg = {
                {"a", "subscribe"},
                {"v", m_subscribed_tokens},
                {"m", m_mode}
            };
            c->send(hdl, sub_msg.dump(), websocketpp::frame::opcode::text);
        }
        
        // Call connect callback
        if (m_on_connect_cb) {
            m_on_connect_cb();
        }
        
    } catch (const std::exception& e) {
        std::cerr << "Error in on_open: " << e.what() << std::endl;
        if (m_on_error_cb) {
            m_on_error_cb(std::string("Error in on_open: ") + e.what());
        }
    }
}

void WebSocketClientWrapper::on_fail(WebSocketClient* c, WebSocketConnectionHandle hdl) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_connected = false;
    
    if (m_on_error_cb) {
        auto con = c->get_con_from_hdl(hdl);
        std::string error = "Connection failed: " + con->get_ec().message();
        m_on_error_cb(error);
    }
}

void WebSocketClientWrapper::on_close(WebSocketClient* c, WebSocketConnectionHandle hdl) {
    std::lock_guard<std::mutex> lock(m_mutex);
    m_connected = false;
    
    if (m_on_close_cb) {
        m_on_close_cb();
    }
}

void WebSocketClientWrapper::on_message(WebSocketClient* c, WebSocketConnectionHandle hdl, WebSocketMessagePtr msg) {
    try {
        std::string payload = msg->get_payload();
        
        // Call the tick callback with the raw message
        if (m_on_tick_cb) {
            m_on_tick_cb(payload);
        }
        
        // Here you can add more specific message handling if needed
        // For example, parsing the JSON and dispatching to different handlers
        
    } catch (const std::exception& e) {
        std::cerr << "Error processing WebSocket message: " << e.what() << std::endl;
        if (m_on_error_cb) {
            m_on_error_cb(std::string("Error processing message: ") + e.what());
        }
    }
}

void WebSocketClientWrapper::send_message(const std::string& message) {
    try {
        if (m_connected && !m_connection_hdl.expired()) {
            m_client.send(m_connection_hdl, message, websocketpp::frame::opcode::text);
        }
    } catch (const std::exception& e) {
        std::cerr << "Error sending WebSocket message: " << e.what() << std::endl;
        if (m_on_error_cb) {
            m_on_error_cb(std::string("Error sending message: ") + e.what());
        }
    }
}

} // namespace hftbot
