from flask import Flask,render_template

app = Flask(__name__)

@app.route('/')
def home():
    return "Welcome to the Flask app!"

@app.route('/about')
def about():
    try:
        return render_template('blog.html')
    except Exception as e:
        pass

if __name__ == '__main__':
    app.run(debug=True)
    