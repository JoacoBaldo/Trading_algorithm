# MLOps - BTC Market Data API

A robust FastAPI application for fetching, storing, and managing cryptocurrency market data with advanced features including dynamic table creation, data deduplication, and cyclic feature engineering.

## 🚀 Features

- **Dynamic Asset Management**: Automatically creates dedicated database tables for each cryptocurrency asset
- **Data Deduplication**: Intelligent duplicate prevention using timestamp-based comparison
- **Cyclic Feature Engineering**: Automatic calculation of seasonal features (month/day cyclical encoding)
- **Flexible Time Range Support**: Fetch data for specific dates or date ranges
- **RESTful API**: Clean endpoints for data ingestion and retrieval
- **SQLite Integration**: Efficient local storage with dynamic schema management
- **Pandas Integration**: Optimized data processing and manipulation

## 📋 Prerequisites

- Python 3.8+
- pip package manager

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd MLOps-BTC
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   uvicorn src.app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api/market-data/
```

### Endpoints

#### 1. Create/Update Market Data (POST)

Fetch and store market data for a specific cryptocurrency.

**Request:**
```http
POST /api/market-data/
Content-Type: application/json

{
  "asset": "BTC-USD",
  "period": "1wk",
  "start_date": "2024-01-01T00:00:00Z",
  "end_date": "2024-12-31T23:59:59Z"
}
```

**Parameters:**
- `asset` (required): Cryptocurrency symbol (e.g., BTC-USD, ETH-USD)
- `period` (optional): Time interval - "1d", "1wk", "1h", "1m", "15m" (default: "d")
- `datetime` (optional): Specific datetime for single data point
- `start_date` (optional): Start date for date range
- `end_date` (optional): End date for date range

**Response:**
```json
{
  "asset": "BTC-USD",
  "period": "1wk",
  "data": [
    {
      "timestamp": "2024-01-01T00:00:00Z",
      "open": 42000.0,
      "high": 43500.0,
      "low": 41500.0,
      "close": 43000.0,
      "volume": 1234567
    }
  ]
}
```

#### 2. List Market Data (GET)

Retrieve stored market data with optional filtering.

**Request:**
```http
GET /api/market-data/?asset=BTC-USD&period=1wk&limit=10
```

**Parameters:**
- `asset` (required): Cryptocurrency symbol
- `period` (optional): Filter by time period
- `start_date` (optional): Filter by start date
- `end_date` (optional): Filter by end date
- `limit` (optional): Maximum number of records (default: 50)

**Response:**
```json
{
  "asset": "BTC-USD",
  "total_records": 10,
  "data": [
    {
      "timestamp": "2024-01-01T00:00:00Z",
      "open": 42000.0,
      "high": 43500.0,
      "low": 41500.0,
      "close": 43000.0,
      "volume": 1234567,
      "period": "1wk",
      "month_sin": 0.0,
      "month_cos": 1.0,
      "doy_sin": 0.0,
      "doy_cos": 1.0
    }
  ],
  "stats": {
    "total_records": 150,
    "first_date": "2020-01-01T00:00:00Z",
    "last_date": "2024-12-31T00:00:00Z",
    "last_price": 43000.0,
    "table_name": "asset_BTC_USD"
  }
}
```

## 🏗️ Architecture

### Project Structure
```
src/
├── app/
│   ├── main.py              # Application entry point
│   └── web/
│       └── mapping.py       # Router configuration
├── core/
│   ├── contracts/          # Data contracts and schemas
│   ├── providers/          # Market data providers
│   └── wire.py             # Dependency injection container
├── entities/              # Domain entities
├── repositories/          # Data access layer
├── usecases/              # Business logic layer
└── entrypoints/
    └── rest/
        └── market_data/   # API handlers
```

### Key Components

- **YahooFinanceProvider**: Fetches data from Yahoo Finance API
- **DynamicMarketDataRepository**: Manages dynamic table creation and data persistence
- **MarketDataUseCase**: Business logic for data processing and storage
- **MarketDataListUseCase**: Business logic for data retrieval and filtering

## 🔧 Configuration

### Database
The application uses SQLite by default. The database file (`mlops_btc.db`) is created automatically in the project root.

### Supported Assets
Any cryptocurrency available on Yahoo Finance can be used:
- BTC-USD (Bitcoin)
- ETH-USD (Ethereum)
- ADA-USD (Cardano)
- And many more...

## 🧪 Usage Examples

### Fetch Bitcoin Weekly Data
```bash
curl -X POST "http://localhost:8000/api/market-data/" \
  -H "Content-Type: application/json" \
  -d '{
    "asset": "BTC-USD",
    "period": "1wk",
    "start_date": "2024-01-01T00:00:00Z"
  }'
```

### List Recent Ethereum Data
```bash
curl "http://localhost:8000/api/market-data/?asset=ETH-USD&limit=20"
```

### Filter by Date Range
```bash
curl "http://localhost:8000/api/market-data/?asset=BTC-USD&start_date=2024-01-01T00:00:00Z&end_date=2024-01-31T23:59:59Z"
```

## 📊 Features Explained

### Dynamic Table Creation
Each cryptocurrency asset gets its own database table:
- `asset_BTC_USD` for Bitcoin data
- `asset_ETH_USD` for Ethereum data
- And so on...

### Data Deduplication
The system automatically prevents duplicate entries by:
- Comparing timestamps and periods
- Keeping the most recent data for conflicts
- Only inserting truly new records

### Cyclic Features
For machine learning readiness, the system calculates:
- `month_sin/month_cos`: Cyclical encoding of months
- `doy_sin/doy_cos`: Cyclical encoding of day-of-year
- Perfect for seasonal pattern analysis

## 🔍 Interactive Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Troubleshooting

### Common Issues

**Q: Getting "No module named" errors**
A: Make sure to install all dependencies: `pip install -r requirements.txt`

**Q: Database connection errors**
A: The SQLite database is created automatically. Ensure write permissions in the project directory.

**Q: No data returned for an asset**
A: Check that the asset symbol is correct and available on Yahoo Finance (e.g., BTC-USD, not BTCUSD).

### Performance Tips

- Use appropriate `limit` parameters for large datasets
- Consider date range filtering for better performance
- The system automatically handles timezone normalization

## 📈 Future Enhancements

- [ ] Real-time WebSocket data streaming
- [ ] Additional data sources integration
- [ ] Advanced analytics endpoints
- [ ] Machine learning model integration
- [ ] Data export capabilities
- [ ] User authentication and API keys
