#include "strategies/strategy_config.hpp"
#include <stdexcept>

namespace hftbot {

// RuleNode static factory method
RuleNode::Ptr RuleNode::fromYaml(const YAML::Node& node) {
    if (!node.IsMap() && !node.IsSequence()) {
        throw std::runtime_error("Invalid rule node format");
    }
    
    // Handle logical operators
    if (node.IsMap()) {
        if (node["all"]) {
            auto andNode = LogicalNode::create(LogicalNode::Op::AND);
            for (const auto& child : node["all"]) {
                andNode->children.push_back(fromYaml(child));
            }
            return andNode;
        } else if (node["any"]) {
            auto orNode = LogicalNode::create(LogicalNode::Op::OR);
            for (const auto& child : node["any"]) {
                orNode->children.push_back(fromYaml(child));
            }
            return orNode;
        } else if (node["condition"]) {
            return ConditionNode::fromYaml(node["condition"]);
        }
    }
    
    // Handle direct condition
    if (node.IsMap() && node["indicator"]) {
        return ConditionNode::fromYaml(node);
    }
    
    throw std::runtime_error("Unknown rule node format");
}

// ConditionNode implementation
bool ConditionNode::evaluate(const std::map<std::string, double>& values) const {
    auto it = values.find(indicator_id);
    if (it == values.end()) {
        throw std::runtime_error("Indicator not found: " + indicator_id);
    }
    
    double indicator_value = it->second;
    double compare_value = 0.0;
    
    // Get the value to compare against
    if (std::holds_alternative<double>(value)) {
        compare_value = std::get<double>(value);
    } else if (std::holds_alternative<std::string>(value)) {
        const std::string& ref_indicator = std::get<std::string>(value);
        auto ref_it = values.find(ref_indicator);
        if (ref_it == values.end()) {
            throw std::runtime_error("Reference indicator not found: " + ref_indicator);
        }
        compare_value = ref_it->second;
    }
    
    // Perform comparison
    if (op == ">") return indicator_value > compare_value;
    if (op == "<") return indicator_value < compare_value;
    if (op == ">=") return indicator_value >= compare_value;
    if (op == "<=") return indicator_value <= compare_value;
    if (op == "==") return std::abs(indicator_value - compare_value) < 1e-9;
    
    throw std::runtime_error("Unsupported operator: " + op);
}

std::shared_ptr<ConditionNode> ConditionNode::fromYaml(const YAML::Node& node) {
    auto condition = std::make_shared<ConditionNode>();

    // Support both formats: "indicator" and "left/right" from UI
    if (node["indicator"]) {
        condition->indicator_id = node["indicator"].as<std::string>();
    } else if (node["left"]) {
        condition->indicator_id = node["left"].as<std::string>();
    } else {
        throw std::runtime_error("Missing 'indicator' or 'left' in condition");
    }

    if (!node["op"] && !node["operator"]) {
        throw std::runtime_error("Missing 'op' or 'operator' in condition");
    }
    condition->op = node["op"] ? node["op"].as<std::string>() : node["operator"].as<std::string>();

    // Support both "value" and "right" fields from UI
    if (node["value"]) {
        if (node["value"].IsScalar()) {
            try {
                condition->value = node["value"].as<double>();
            } catch (const YAML::BadConversion&) {
                condition->value = node["value"].as<std::string>();
            }
        }
    } else if (node["ref_indicator"]) {
        condition->value = node["ref_indicator"].as<std::string>();
    } else if (node["right"]) {
        // Right can be a number or indicator name
        if (node["right"].IsScalar()) {
            try {
                condition->value = node["right"].as<double>();
            } catch (const YAML::BadConversion&) {
                condition->value = node["right"].as<std::string>();
            }
        }
    } else {
        throw std::runtime_error("Condition must have either 'value', 'ref_indicator', or 'right'");
    }
    
    return condition;
}

// LogicalNode implementation
bool LogicalNode::evaluate(const std::map<std::string, double>& values) const {
    if (children.empty()) {
        return false;
    }
    
    if (op == Op::AND) {
        for (const auto& child : children) {
            if (!child->evaluate(values)) {
                return false;
            }
        }
        return true;
    } else { // OR
        for (const auto& child : children) {
            if (child->evaluate(values)) {
                return true;
            }
        }
        return false;
    }
}

std::shared_ptr<LogicalNode> LogicalNode::create(Op op) {
    auto node = std::make_shared<LogicalNode>();
    node->op = op;
    return node;
}

} // namespace hftbot
