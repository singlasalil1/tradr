#include "broker/broker_interface.hpp"
#include "broker/kite_broker.hpp"
#include <stdexcept>

namespace hftbot {

// Initialize static member
std::map<std::string, std::function<std::shared_ptr<IBroker>(const std::string&, const std::string&)>> 
    BrokerFactory::creators_ = {
        {"kite", 
            [](const std::string& api_key, const std::string& access_token) -> std::shared_ptr<IBroker> {
                return std::make_shared<KiteBroker>(api_key, access_token);
            }
        }
    };

std::shared_ptr<IBroker> BrokerFactory::create_broker(
    const std::string& broker_type,
    const std::string& api_key,
    const std::string& access_token) {
    
    auto it = creators_.find(broker_type);
    if (it == creators_.end()) {
        throw std::runtime_error("Unknown broker type: " + broker_type);
    }
    return it->second(api_key, access_token);
}

bool BrokerFactory::register_broker(
    const std::string& broker_type,
    std::function<std::shared_ptr<IBroker>(const std::string&, const std::string&)> creator) {
    
    return creators_.emplace(broker_type, creator).second;
}

} // namespace hftbot
