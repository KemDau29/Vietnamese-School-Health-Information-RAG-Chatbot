const express = require('express');
const axios = require('axios');
const path = require('path');
const app = express();

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));
app.use(express.static('public'));
// Giả sử bạn dùng Handlebars
app.set('view engine', 'hbs'); 

app.get('/', (req, res) => {
    res.render('chat'); // Tên file giao diện của bạn
});
app.get('/gioi-thieu', (req, res) => {
    res.render('gioi-thieu'); 
});
app.get('/huong-dan', (req, res) => {
    res.render('huong-dan');
});
app.post('/chat', async (req, res) => {
    const userQuery = req.body.query;
    try {
        // Gọi tới Python FastAPI chạy ở port 8000
        const aiResponse = await axios.post('http://localhost:8000/ask', {
            text: userQuery
        });

        // Trả dữ liệu về cho Frontend
        res.json({
            answer: aiResponse.data.answer,
            sources: aiResponse.data.sources
        });
    } catch (error) {
        console.error("Lỗi kết nối AI Service:", error.message);
        res.status(500).json({ error: "AI Service Down" });
    }
});

app.listen(3000, () => console.log('🌍 Web: http://localhost:3000'));