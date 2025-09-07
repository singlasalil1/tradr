#include <iostream>
#include <memory>
#include <broker/broker_interface.hpp>

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "Usage: " << argv[0] << " <api_key> <access_token>" << std::endl;
        return 1;
    }

    std::string api_key = argv[1];
    std::string access_token = argv[2];

    try {
        // Create a Kite broker instance using the factory
        auto broker = hftbot::BrokerFactory::create_broker("kite", api_key, access_token);
        
        // Example: Get historical data for RELIANCE for the last 5 days
        std::string instrument_token = "738561"; // Example: RELIANCE token
        std::string from_date = "2023-01-01";
        std::string to_date = "2023-01-05";
        
        std::cout << "Fetching historical data for RELIANCE..." << std::endl;
        auto historical_data = broker->get_historical_data(instrument_token, from_date, to_date);
        
        std::cout << "Fetched " << historical_data.candles.size() << " candles" << std::endl;
        
        // Example: Place a new order (commented out for safety)
        /*
        hftbot::OrderRequest order{
            .trading_symbol = "RELIANCE",
            .exchange = "NSE",
            .transaction_type = "BUY",
            .quantity = 1,
            .order_type = hftbot::OrderType::MARKET,
            .product = hftbot::ProductType::INTRADAY,
            .validity = hftbot::Validity::DAY
        };
        
        auto order_response = broker->place_order(order);
        std::cout << "Order placed. Order ID: " << order_response.order_id << std::endl;
        */
        
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}
