const express = require("express");
const { MongoClient } = require("mongodb");
const MarkdownIt = require("markdown-it");
const cors = require("cors");
const axios = require("axios");

const app = express();
app.use(cors());
app.use(express.json());

const md = new MarkdownIt({
  html: true,
  linkify: true,
  typographer: true
});

// 🔗 MongoDB connection
const MONGO_URI = "mongodb+srv://saiharshatech:OdvTv6ex3wWH17wX@cluster0.md683vl.mongodb.net/";
const DB_NAME = "article_system";
const COLLECTION_NAME = "Article_Collection";

const FLASK_API = "http://localhost:5000/generate-article";

let collection;

// Connect once at startup
async function connectDB() {
  const client = new MongoClient(MONGO_URI);
  await client.connect();
  console.log("✅ Connected to MongoDB");

  const db = client.db(DB_NAME);
  collection = db.collection(COLLECTION_NAME);
}

connectDB();

// ---------------------- ROUTES ----------------------

// 🏠 Home page - Display all articles
app.get("/", async (req, res) => {
  try {
    const articles = await collection.find({}, { projection: { topic: 1 } }).toArray();

    let articleLinks = articles.map(article => 
      `<li><a href="/article/${encodeURIComponent(article.topic)}">${article.topic}</a></li>`
    ).join("");

    const html = `
      <html>
        <head>
          <title>📚 Article Library</title>
          <style>
            * {margin:0;padding:0;box-sizing:border-box;}

            body {
              font-family:'Segoe UI',Tahoma;
              background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
              min-height:100vh;
              padding:40px 20px;
            }

            .container {
              max-width:800px;
              margin:0 auto;
              background:white;
              border-radius:12px;
              box-shadow:0 20px 60px rgba(0,0,0,0.3);
              padding:40px;
            }

            h1 {
              color:#333;
              margin-bottom:20px;
              text-align:center;
              font-size:2.5em;
            }

            .create-btn {
              display:block;
              margin:20px auto;
              padding:12px 25px;
              font-size:16px;
              border:none;
              border-radius:8px;
              background:#667eea;
              color:white;
              cursor:pointer;
            }

            .create-btn:hover {
              background:#764ba2;
            }

            .articles-list {list-style:none;}

            .articles-list li {
              margin:15px 0;
              border-bottom:1px solid #eee;
              padding:15px 0;
            }

            .articles-list a {
              color:#667eea;
              text-decoration:none;
              font-size:1.2em;
              font-weight:500;
            }

            .articles-list a:hover {
              color:#764ba2;
              transform:translateX(10px);
            }

            .empty {
              text-align:center;
              color:#999;
              padding:40px;
            }
          </style>
        </head>

        <body>

          <div class="container">

            <h1>📚 Article Library</h1>

            <button class="create-btn" onclick="createArticle()">
              ➕ Create Article
            </button>

            ${articles.length > 0 
              ? `<ul class="articles-list">${articleLinks}</ul>` 
              : '<div class="empty">No articles yet.</div>'
            }

          </div>

          <script>

            async function createArticle(){

              const topic = prompt("Enter topic for article:");
              alert("Article generation may take a few seconds. Please wait...");
              if(!topic) return;

              const res = await fetch("/generate-article",{
                method:"POST",
                headers:{"Content-Type":"application/json"},
                body:JSON.stringify({topic})
              });

              const data = await res.json();

              alert(data.message);

              location.reload();

            }

          </script>

        </body>

      </html>
    `;

    res.send(html);
  } catch (err) {
    res.status(500).send("<h1>Error loading articles</h1>");
  }
});


// 🧠 NEW ROUTE: call Flask AI generator
app.post("/generate-article", async (req, res) => {

  try {

    const { topic } = req.body;

    if(!topic){
      return res.status(400).json({error:"Topic required"});
    }

    console.log("Generating article:", topic);

    const response = await axios.post(FLASK_API,{
      topic: topic
    });

    res.json({
      message: "✅ Article generation started"
    });

  } catch (err) {

    console.error(err.message);

    res.status(500).json({
      error:"Failed to generate article"
    });

  }

});


// 1️⃣ Get list of all article topics
app.get("/articles", async (req, res) => {
  try {
    const articles = await collection.find({}, { projection: { topic: 1 } }).toArray();
    res.json(articles);
  } catch (err) {
    res.status(500).json({ error: "Failed to fetch articles" });
  }
});


// 2️⃣ Get a specific article
app.get("/article/:topic", async (req, res) => {

  const topic = req.params.topic;

  const article = await collection.findOne({ topic });

  if (!article) {
    return res.status(404).send("<h1>Article not found</h1>");
  }

  let markdownContent = article.content;
  const images = article.images || [];

  images.forEach((url, index) => {
    const placeholder = `[[IMAGE_${index + 1}]]`;
    const markdownImg = `![Article image ${index + 1}](${url})`;
    markdownContent = markdownContent.replaceAll(placeholder, markdownImg);
  });

  const html = md.render(markdownContent);

  res.send(`
    <html>

      <head>
        <title>${article.topic}</title>

        <style>

          body{
            font-family:Segoe UI;
            background:#f5f5f5;
            line-height:1.6;
          }

          .header{
            background:linear-gradient(135deg,#667eea,#764ba2);
            color:white;
            padding:30px;
            text-align:center;
          }

          .container{
            max-width:900px;
            margin:auto;
            padding:40px;
          }

          .content{
            background:white;
            padding:40px;
            border-radius:8px;
            box-shadow:0 2px 10px rgba(0,0,0,0.1);
          }

          img{
            max-width:100%;
            margin:20px auto;
            display:block;
          }

        </style>

      </head>

      <body>

        <div class="header">
          <h1>${article.topic}</h1>
          <a href="/" style="color:white">← Back</a>
        </div>

        <div class="container">
          <div class="content">
            ${html}
          </div>
        </div>

      </body>

    </html>
  `);

});


// ---------------------- START SERVER ----------------------

const PORT = 3000;

app.listen(PORT, () => {
  console.log(`🚀 Server running at http://localhost:${PORT}`);
});