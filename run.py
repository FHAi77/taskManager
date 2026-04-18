from app import app, init_db

if __name__ == '__main__':
    init_db()
    print("Starting Task Manager server...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5001)
