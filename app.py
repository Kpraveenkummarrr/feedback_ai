from flask import Flask, render_template, request, redirect, Response
from flask_sqlalchemy import SQLAlchemy
from textblob import TextBlob
import csv, io

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///feedback.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ------------------ MODEL ------------------
class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    rating = db.Column(db.Integer)
    message = db.Column(db.Text)
    sentiment = db.Column(db.String(20))




# ------------------ ROUTES ------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form['name']
    rating = int(request.form['rating'])
    message = request.form['message']

    polarity = TextBlob(message).sentiment.polarity
    sentiment = "Positive" if polarity > 0 else "Negative" if polarity < 0 else "Neutral"

    fb = Feedback(name=name, rating=rating, message=message, sentiment=sentiment)
    db.session.add(fb)
    db.session.commit()
    return redirect('/')



@app.route('/admin')
def admin():
    feedbacks = Feedback.query.all()

    positive = Feedback.query.filter_by(sentiment='Positive').count()
    negative = Feedback.query.filter_by(sentiment='Negative').count()
    neutral = Feedback.query.filter_by(sentiment='Neutral').count()

    avg_rating = round(db.session.query(db.func.avg(Feedback.rating)).scalar() or 0, 1)

    return render_template(
        'admin.html',
        feedbacks=feedbacks,
        positive=positive,
        negative=negative,
        neutral=neutral,
        avg_rating=avg_rating
    )


# ------------------ SAFE DELETE ------------------
@app.route('/delete/<int:id>')
def delete(id):
    fb = Feedback.query.get_or_404(id)  # FIX
    db.session.delete(fb)
    db.session.commit()
    return redirect('/admin')



# ------------------ SAFE EXPORT ------------------
@app.route('/export')
def export():
    feedbacks = Feedback.query.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Name', 'Rating', 'Message', 'Sentiment'])

    for f in feedbacks:
        writer.writerow([f.id, f.name, f.rating, f.message, f.sentiment])

    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            "Content-Disposition": "attachment;filename=feedback.csv"
        }
    )



# ------------------ MAIN ------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
