#pragma once

#include <string>
#include <vector>
#include <map>
#include <memory>
#include <yaml-cpp/yaml.h>
#include "broker/broker_config.hpp"

namespace hftbot {

// Forward declarations
class Indicator;

// Price source for indicators
enum class PriceSource {
    OPEN,
    HIGH,
    LOW,
    CLOSE,
    VOLUME,
    TYPICAL,  // (H + L + C) / 3
    WEIGHTED  // (H + L + 2*C) / 4
};

// Indicator configuration
struct IndicatorConfig {
    std::string id;
    std::string type;
    std::map<std::string, double> numeric_params;
    std::map<std::string, std::string> string_params;
    PriceSource price_source = PriceSource::CLOSE;
    
    static IndicatorConfig fromYaml(const std::string& id, const YAML::Node& node);
    
    template<typename T>
    T getParam(const std::string& name, const T& default_value) const {
        if constexpr (std::is_same_v<T, double> || std::is_same_v<T, int> || std::is_same_v<T, bool>) {
            auto it = numeric_params.find(name);
            return it != numeric_params.end() ? static_cast<T>(it->second) : default_value;
        } else {
            auto it = string_params.find(name);
            return it != string_params.end() ? it->second : default_value;
        }
    }
};

// Base class for rule nodes
class RuleNode {
public:
    using Ptr = std::shared_ptr<RuleNode>;
    virtual ~RuleNode() = default;
    virtual bool evaluate(const std::map<std::string, double>& values) const = 0;
    static Ptr fromYaml(const YAML::Node& node);
};

// Condition node (leaf node)
class ConditionNode : public RuleNode {
public:
    std::string indicator_id;
    std::string op;  // >, <, ==, >=, <=
    std::variant<double, std::string> value;  // Can be a number or another indicator ID
    
    bool evaluate(const std::map<std::string, double>& values) const override;
    static std::shared_ptr<ConditionNode> fromYaml(const YAML::Node& node);
};

// Logical operator node (AND/OR)
class LogicalNode : public RuleNode {
public:
    enum class Op { AND, OR };
    
    Op op;
    std::vector<Ptr> children;
    
    bool evaluate(const std::map<std::string, double>& values) const override;
    static std::shared_ptr<LogicalNode> create(Op op);
};

// Trading rule (entry/exit)
struct TradingRule {
    RuleNode::Ptr root;
    
    static TradingRule fromYaml(const YAML::Node& node);
    bool evaluate(const std::map<std::string, double>& indicator_values) const {
        return root ? root->evaluate(indicator_values) : false;
    }
};

// Instrument configuration
struct InstrumentConfig {
    std::string symbol;
    std::string exchange;
    int quantity;
    
    static InstrumentConfig fromYaml(const YAML::Node& node);
};

// Strategy settings
struct StrategySettings {
    int max_open_positions;
    double risk_per_trade;
    int default_quantity;
    
    static StrategySettings fromYaml(const YAML::Node& node);
};

// Complete strategy configuration
class StrategyConfig {
public:
    std::string name;
    StrategySettings settings;
    BrokerConfig broker;  // Added broker configuration
    std::map<std::string, IndicatorConfig> indicators;
    TradingRule entry_rule;
    TradingRule exit_rule;
    std::vector<InstrumentConfig> instruments;
    
    static std::shared_ptr<StrategyConfig> loadFromFile(const std::string& filepath);
    
private:
    static void loadIndicators(const YAML::Node& node, 
                             std::map<std::string, IndicatorConfig>& indicators);
    
    static TradingRule loadRule(const YAML::Node& node, const std::string& rule_name);
};

} // namespace hftbot
