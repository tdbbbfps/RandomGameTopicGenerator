# 隨機遊戲主題與元素生成器

這個專案提供一個簡易的服務讓使用者生成不同遊戲核心玩法組合與遊戲設計的元素，幫助使用者快速發想遊戲原型。
透過大語言模型根據隨機遊戲組合、創意等級，生成不同種類的遊戲設計元素，提供使用者參考。

# 安裝方法:

1.透過uv：

```
uv sync
```

2.透過docker：

```
docker build -t random-game-topic-generator .
```

# 如何使用：

1.直接使用streamlit啟動：

```
streamlit run src/app.py
```

2.透過docker啟動：

```
docker run --name random-game-topic-app -p 8501:8501 random-game-topic-generator
```

在畫面左方側邊欄設置模型供應商、