# app/config.py
MONGO_URL = 'mongodb://localhost:27017/'
#MONGO_URL = 'mongodb+srv://RPV_DB:rpv121234@cluster0.gkjvrbx.mongodb.net/?retryWrites=true&w=majority'
MONGO_DB = "calculadoraDB"

ACCESS_TOKEN_EXPIRE_MINUTES = 6
SECRET_KEY = "GELSON"
ALGORITHM = "HS256"