ship() {
    # 1. Stage all modifications and newly created template files
    git add .

    # 2. Commit using the text message you typed in the quotes
    git commit -m "$1"

    # 3. Push it directly to Render's tracking pipeline
    git push origin main
}
alias matrix="cd ~/uace_webapp && python app.py"
