#pragma once

#include <boost/asio.hpp>
#include <functional>
#include <string>
#include <memory>
#include <vector>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <websocketpp/client.hpp>
#include <websocketpp/config/asio_client.hpp> 

namespace hftbot {

using WebSocketClient = websocketpp::client<websocketpp::config::asio_tls_client>;
using WebSocketMessagePtr = WebSocketClient::message_ptr;
using WebSocketConnectionHandle = websocketpp::lib::weak_ptr<void>;

/**
 * @brief Callback types for WebSocket events
 */
using OnTickCallback = std::function<void(const std::string&)>;
using OnConnectCallback = std::function<void()>;
using OnCloseCallback = std::function<void()>;
using OnErrorCallback = std::function<void(const std::string&)>;

/**
 * @brief WebSocket client for real-time market data
 */
class WebSocketClientWrapper {
public:
    WebSocketClientWrapper();
    ~WebSocketClientWrapper();

    // Delete copy and move constructors
    WebSocketClientWrapper(const WebSocketClientWrapper&) = delete;
    WebSocketClientWrapper& operator=(const WebSocketClientWrapper&) = delete;

    /**
     * @brief Connect to WebSocket server
     * @param uri WebSocket server URI
     * @param api_key Kite Connect API key
     * @param access_token Access token for authentication
     * @param tokens List of instrument tokens to subscribe to
     */
    void connect(
        const std::string& uri,
        const std::string& api_key,
        const std::string& access_token,
        const std::vector<uint32_t>& tokens);

    /**
     * @brief Disconnect from WebSocket server
     */
    void disconnect();

    /**
     * @brief Check if WebSocket is connected
     */
    bool is_connected() const;

    // Set callbacks
    void set_on_tick_callback(OnTickCallback callback);
    void set_on_connect_callback(OnConnectCallback callback);
    void set_on_close_callback(OnCloseCallback callback);
    void set_on_error_callback(OnErrorCallback callback);

    /**
     * @brief Subscribe to additional tokens
     * @param tokens List of instrument tokens to subscribe to
     */
    void subscribe(const std::vector<uint32_t>& tokens);

    /**
     * @brief Unsubscribe from tokens
     * @param tokens List of instrument tokens to unsubscribe from
     */
    void unsubscribe(const std::vector<uint32_t>& tokens);

    /**
     * @brief Set mode for the WebSocket connection
     * @param mode Mode to set (full, quote, ltp)
     */
    void set_mode(const std::string& mode);

private:
    void run();
    void on_open(WebSocketClient* c, WebSocketConnectionHandle hdl);
    void on_fail(WebSocketClient* c, WebSocketConnectionHandle hdl);
    void on_close(WebSocketClient* c, WebSocketConnectionHandle hdl);
    void on_message(WebSocketClient* c, WebSocketConnectionHandle hdl, WebSocketMessagePtr msg);
    void send_message(const std::string& message);

    WebSocketClient m_client;
    WebSocketConnectionHandle m_connection_hdl;
    std::unique_ptr<std::thread> m_io_thread;
    
    // Callbacks
    OnTickCallback m_on_tick_cb;
    OnConnectCallback m_on_connect_cb;
    OnCloseCallback m_on_close_cb;
    OnErrorCallback m_on_error_cb;

    std::string m_api_key;
    std::string m_access_token;
    std::vector<uint32_t> m_subscribed_tokens;
    std::string m_mode = "full";
    
    mutable std::mutex m_mutex;
    bool m_running = false;
    bool m_connected = false;
};

} // namespace hftbot
