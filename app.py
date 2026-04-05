from flask import Flask, request, render_template
import pandas as pd
import random
from flask_sqlalchemy import SQLAlchemy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# Load CSV files
trending_products = pd.read_csv("Product_Recommendation/models/trending_products.csv")
train_data = pd.read_csv("Product_Recommendation/models/clean_data.csv")

# Check for required column
assert 'Tags' in train_data.columns, "'Tags' column is missing from clean_data.csv"

# Database configuration
app.secret_key = "alskdjfwoeieiurlskdjfslkdjf"
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:@localhost/ecom"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class Signup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Signin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)

# Truncate function
def truncate(text, length):
    return text[:length] + "..." if len(text) > length else text

# Recommendation system
def content_based_recommendations(train_data, item_name, top_n=10):
    # Match product name case-insensitively and partially
    matched_items = train_data[train_data['Name'].str.contains(item_name, case=False, na=False)]
    
    print("User input:", item_name)
    print("Matched items:", matched_items['Name'].tolist())

    if matched_items.empty:
        return pd.DataFrame()
    
    item_index = matched_items.index[0]
    
    tfidf_vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf_vectorizer.fit_transform(train_data['Tags'].fillna(''))
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

    similar_items = list(enumerate(cosine_sim[item_index]))
    similar_items = sorted(similar_items, key=lambda x: x[1], reverse=True)
    top_similar_items = similar_items[1:top_n+1]
    recommended_indices = [x[0] for x in top_similar_items]
    
    recommended_items = train_data.iloc[recommended_indices][['Name', 'ReviewCount', 'Brand', 'ImageURL', 'Rating']]
    print("Recommendations generated:", recommended_items.shape[0])
    return recommended_items

# Static image pool
random_image_urls = [
    "static/img_1.png", "static/img_2.png", "static/img_3.png", "static/img_4.png",
    "static/img_5.png", "static/img_6.png", "static/img_7.png", "static/img_8.png"
]

@app.route("/")
@app.route("/index")
def index():
    images = [random.choice(random_image_urls) for _ in range(len(trending_products))]
    price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]
    return render_template('index.html',
                           trending_products=trending_products.head(8),
                           truncate=truncate,
                           random_product_image_urls=images,
                           random_price=random.choice(price))

@app.route("/main")
def main():
    return render_template('main.html', content_based_rec=pd.DataFrame(), message=None)

@app.route("/signup", methods=['POST', 'GET'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        new_user = Signup(username=username, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()

        images = [random.choice(random_image_urls) for _ in range(len(trending_products))]
        price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]
        return render_template('index.html',
                               trending_products=trending_products.head(8),
                               truncate=truncate,
                               random_product_image_urls=images,
                               random_price=random.choice(price),
                               signup_message="User signed up successfully!")

    return render_template('signup.html')

@app.route("/signin", methods=['POST', 'GET'])
def signin():
    if request.method == 'POST':
        username = request.form['signinUsername']
        password = request.form['signinPassword']
        user = Signin(username=username, password=password)
        db.session.add(user)
        db.session.commit()

        images = [random.choice(random_image_urls) for _ in range(len(trending_products))]
        price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]
        return render_template('index.html',
                               trending_products=trending_products.head(8),
                               truncate=truncate,
                               random_product_image_urls=images,
                               random_price=random.choice(price),
                               signup_message="User signed in successfully!")

    return render_template('signin.html')

@app.route("/recommendations", methods=['POST', 'GET'])
def recommendations():
    if request.method == 'POST':
        prod = request.form.get('prod')
        nbr = request.form.get('nbr')

        if not prod or not nbr or not nbr.isdigit():
            return render_template('main.html', content_based_rec=pd.DataFrame(), message="Please enter a valid product name and number.")

        nbr = int(nbr)
        content_based_rec = content_based_recommendations(train_data, prod, top_n=nbr)

        if content_based_rec.empty:
            return render_template('main.html', content_based_rec=pd.DataFrame(), message="No recommendations found.")

        images = [random.choice(random_image_urls) for _ in range(len(content_based_rec))]
        price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]
        return render_template('main.html',
                               content_based_rec=content_based_rec,
                               truncate=truncate,
                               random_product_image_urls=images,
                               random_price=random.choice(price),
                               message=None)

    return render_template('main.html', content_based_rec=pd.DataFrame(), message=None)

if __name__ == '__main__':
    app.run(debug=True)