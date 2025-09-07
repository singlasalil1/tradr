#include "strategies/strategy_config.hpp"
#include <stdexcept>

namespace hftbot {

// Helper function to parse price source
PriceSource parsePriceSource(const std::string& source) {
    static const std::map<std::string, PriceSource> source_map = {
        {"open", PriceSource::OPEN},
        {"high", PriceSource::HIGH},
        {"low", PriceSource::LOW},
        {"close", PriceSource::CLOSE},
        {"volume", PriceSource::VOLUME},
        {"typical", PriceSource::TYPICAL},
        {"weighted", PriceSource::WEIGHTED}
    };
    
    auto it = source_map.find(source);
    return it != source_map.end() ? it->second : PriceSource::CLOSE;
}

// IndicatorConfig implementation
IndicatorConfig IndicatorConfig::fromYaml(const std::string& id, const YAML::Node& node) {
    if (!node["type"]) {
        throw std::runtime_error("Indicator config missing 'type' field");
    }
    
    IndicatorConfig config;
    config.id = id;
    config.type = node["type"].as<std::string>();
    
    // Parse price source if specified
    if (node["price"]) {
        config.price_source = parsePriceSource(node["price"].as<std::string>());
    }
    
    // Parse all parameters
    for (const auto& param : node) {
        const std::string& key = param.first.as<std::string>();
        
        // Skip already processed fields
        if (key == "type" || key == "price") {
            continue;
        }
        
        // Handle numeric parameters
        if (param.second.IsScalar()) {
            try {
                config.numeric_params[key] = param.second.as<double>();
            } catch (const YAML::BadConversion&) {
                config.string_params[key] = param.second.as<std::string>();
            }
        }
        // Handle map parameters (for indicators with complex configs)
        else if (param.second.IsMap()) {
            // Convert to string representation for now
            std::ostringstream oss;
            oss << param.second;
            config.string_params[key] = oss.str();
        }
    }
    
    return config;
}

// RuleCondition implementation
RuleCondition RuleCondition::fromYaml(const YAML::Node& node) {
    RuleCondition condition;
    
    // Handle simple condition (indicator op value)
    if (node.IsMap() && node["indicator"]) {
        condition.indicator_id = node["indicator"].as<std::string>();
        condition.op = node["op"].as<std::string>();
        
        if (node["value"]) {
            condition.value = node["value"].as<double>();
        } else if (node["ref_indicator"]) {
            condition.ref_indicator = node["ref_indicator"].as<std::string>();
        }
    }
    
    return condition;
}

// TradingRule implementation
TradingRule TradingRule::fromYaml(const YAML::Node& node) {
    TradingRule rule;
    
    if (node.IsSequence()) {
        // For backward compatibility, treat sequence as AND of conditions
        auto andNode = LogicalNode::create(LogicalNode::Op::AND);
        for (const auto& cond_node : node) {
            andNode->children.push_back(RuleNode::fromYaml(cond_node));
        }
        rule.root = andNode;
    } else if (node.IsMap()) {
        rule.root = RuleNode::fromYaml(node);
    }
    
    return rule;
}

bool TradingRule::evaluate(const std::map<std::string, double>& indicator_values) const {
    bool result = true;
    
    for (const auto& condition : conditions) {
        auto it = indicator_values.find(condition.indicator_id);
        if (it == indicator_values.end()) {
            throw std::runtime_error("Indicator not found: " + condition.indicator_id);
        }
        
        double value = it->second;
        double compare_value = condition.value;
        
        if (!condition.ref_indicator.empty()) {
            auto ref_it = indicator_values.find(condition.ref_indicator);
            if (ref_it == indicator_values.end()) {
                throw std::runtime_error("Reference indicator not found: " + condition.ref_indicator);
            }
            compare_value = ref_it->second;
        }
        
        bool condition_met = false;
        if (condition.op == ">") condition_met = (value > compare_value);
        else if (condition.op == "<") condition_met = (value < compare_value);
        else if (condition.op == "==") condition_met = (value == compare_value);
        else if (condition.op == ">=") condition_met = (value >= compare_value);
        else if (condition.op == "<=") condition_met = (value <= compare_value);
        
        if (!condition_met) {
            result = false;
            break;
        }
    }
    
    return result;
}

// InstrumentConfig implementation
InstrumentConfig InstrumentConfig::fromYaml(const YAML::Node& node) {
    InstrumentConfig config;
    config.symbol = node["symbol"].as<std::string>();
    config.exchange = node["exchange"].as<std::string>();
    config.quantity = node["quantity"] ? node["quantity"].as<int>() : 0;
    return config;
}

// StrategySettings implementation
StrategySettings StrategySettings::fromYaml(const YAML::Node& node) {
    StrategySettings settings;
    settings.max_open_positions = node["max_open_positions"].as<int>(5);
    settings.risk_per_trade = node["risk_per_trade"].as<double>(0.02);
    settings.default_quantity = node["default_quantity"].as<int>(1);
    return settings;
}

// StrategyConfig implementation
std::shared_ptr<StrategyConfig> StrategyConfig::loadFromFile(const std::string& filepath) {
    auto config = std::make_shared<StrategyConfig>();
    YAML::Node yaml = YAML::LoadFile(filepath);
    
    // Load basic info (support both nested and flat structure)
    if (yaml["strategy"]) {
        // Nested structure (legacy)
        config->name = yaml["strategy"]["name"].as<std::string>("unnamed_strategy");
        
        // Load settings
        if (yaml["strategy"]["settings"]) {
            config->settings = StrategySettings::fromYaml(yaml["strategy"]["settings"]);
        }
        
        // Load broker configuration (if present)
        if (yaml["strategy"]["broker"]) {
            config->broker = BrokerConfig::fromYaml(yaml["strategy"]["broker"]);
        }
        
        // Load indicators, rules, instruments with "strategy" prefix...
        if (yaml["strategy"]["indicators"]) {
            loadIndicators(yaml["strategy"]["indicators"], config->indicators);
        }
        
        if (yaml["strategy"]["rules"]) {
            if (yaml["strategy"]["rules"]["entry"]) {
                config->entry_rule = loadRule(yaml["strategy"]["rules"]["entry"], "entry");
            }
            if (yaml["strategy"]["rules"]["exit"]) {
                config->exit_rule = loadRule(yaml["strategy"]["rules"]["exit"], "exit");
            }
        }
        
        if (yaml["strategy"]["instruments"]) {
            for (const auto& inst_node : yaml["strategy"]["instruments"]) {
                config->instruments.push_back(InstrumentConfig::fromYaml(inst_node));
            }
        }
    } else {
        // Flat structure (new format)
        config->name = yaml["name"].as<std::string>("unnamed_strategy");
        
        // Load settings
        if (yaml["settings"]) {
            config->settings = StrategySettings::fromYaml(yaml["settings"]);
        }
        
        // Load broker configuration
        if (yaml["broker"]) {
            config->broker = BrokerConfig::fromYaml(yaml["broker"]);
        } else {
            // Set default to paper trading if no broker config
            config->broker.broker_type = "paper";
            config->broker.trading_mode = TradingMode::PAPER;
            config->broker.initial_capital = 100000.0;
        }
        
        // Load indicators
        if (yaml["indicators"]) {
            loadIndicators(yaml["indicators"], config->indicators);
        }
        
        // Load rules
        if (yaml["entry_rule"]) {
            config->entry_rule = loadRule(yaml["entry_rule"], "entry");
        }
        if (yaml["exit_rule"]) {
            config->exit_rule = loadRule(yaml["exit_rule"], "exit");
        }
        
        // Load instruments
        if (yaml["instruments"]) {
            for (const auto& inst_node : yaml["instruments"]) {
                config->instruments.push_back(InstrumentConfig::fromYaml(inst_node));
            }
        }
    }
    
    return config;
}

void StrategyConfig::loadIndicators(const YAML::Node& node, 
                                   std::map<std::string, IndicatorConfig>& indicators) {
    for (const auto& it : node) {
        std::string id = it.first.as<std::string>();
        indicators[id] = IndicatorConfig::fromYaml(id, it.second);
    }
}

TradingRule StrategyConfig::loadRule(const YAML::Node& node, const std::string& rule_name) {
    return TradingRule::fromYaml(node);
}

} // namespace hftbot
