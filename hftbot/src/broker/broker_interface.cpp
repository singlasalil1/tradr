#include "broker/broker_interface.hpp"
// #include "broker/kite_broker.hpp"  // Temporarily disabled due to websocket issues
#include "broker/broker_config.hpp"
#include <stdexcept>

namespace hftbot {

// Initialize static members
std::map<std::string, std::function<std::shared_ptr<IBroker>(const BrokerConfig&)>> 
    BrokerFactory::creators_ = {
        // {"kite", 
        //     [](const BrokerConfig& config) -> std::shared_ptr<IBroker> {
        //         return std::make_shared<KiteBroker>(config.api_key, config.access_token);
        //     }
        // },
        {"paper", 
            [](const BrokerConfig& config) -> std::shared_ptr<IBroker> {
                return std::make_shared<PaperBroker>(config);
            }
        },
        {"backtest", 
            [](const BrokerConfig& config) -> std::shared_ptr<IBroker> {
                return std::make_shared<BacktestBroker>(config);
            }
        }
    };

// Legacy creators for backward compatibility
std::map<std::string, std::function<std::shared_ptr<IBroker>(const std::string&, const std::string&)>> 
    BrokerFactory::legacy_creators_ = {
        // {"kite", 
        //     [](const std::string& api_key, const std::string& access_token) -> std::shared_ptr<IBroker> {
        //         return std::make_shared<KiteBroker>(api_key, access_token);
        //     }
        // }
    };

std::shared_ptr<IBroker> BrokerFactory::create_broker(const BrokerConfig& config) {
    auto it = creators_.find(config.broker_type);
    if (it == creators_.end()) {
        throw std::runtime_error("Unknown broker type: " + config.broker_type);
    }
    return it->second(config);
}

std::shared_ptr<IBroker> BrokerFactory::create_broker(
    const std::string& broker_type,
    const std::string& api_key,
    const std::string& access_token) {
    
    auto it = legacy_creators_.find(broker_type);
    if (it == legacy_creators_.end()) {
        throw std::runtime_error("Unknown broker type: " + broker_type);
    }
    return it->second(api_key, access_token);
}

bool BrokerFactory::register_broker(
    const std::string& broker_type,
    std::function<std::shared_ptr<IBroker>(const BrokerConfig&)> creator) {
    
    return creators_.emplace(broker_type, creator).second;
}

} // namespace hftbot
