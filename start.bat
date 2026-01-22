docker rm -f random-game-topic-app
docker run --name random-game-topic-app -p 8501:8501 random-game-topic-generator
pause