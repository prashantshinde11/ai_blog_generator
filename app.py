from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
import openai
import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blogs.db'
app.config['SECRET_KEY'] = 'supersecretkey'

db = SQLAlchemy(app)

# ---- Your OpenAI API key ----
openai.api_key = "YOUR_OPENAI_API_KEY"

# ---- Database Model ----
class Blog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(200))
    tone = db.Column(db.String(50))
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

# ---- Routes ----
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    topic = request.form['topic']
    tone = request.form['tone']

    prompt = f"Write a {tone} blog about {topic} in around 250 words with an introduction and conclusion."

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a professional blog writer."},
            {"role": "user", "content": prompt}
        ]
    )

    content = response['choices'][0]['message']['content']

    new_blog = Blog(topic=topic, tone=tone, content=content)
    db.session.add(new_blog)
    db.session.commit()

    return render_template('result.html', topic=topic, content=content)

@app.route('/history')
def history():
    blogs = Blog.query.order_by(Blog.created_at.desc()).all()
    return render_template('history.html', blogs=blogs)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
