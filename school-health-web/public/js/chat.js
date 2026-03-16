const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const chatBox = document.getElementById('chat-box');
const chatInner = chatBox.querySelector('.chat-inner');

// Hàm gửi câu hỏi từ các thẻ gợi ý
function sendSuggestion(text) {
    userInput.value = text;
    handleChat();
}

// Hàm thêm tin nhắn vào màn hình
function addMessage(role, text) {
    // Ẩn empty-state nếu đây là tin nhắn đầu tiên
    const emptyState = document.querySelector('.empty-state');
    if (emptyState) emptyState.style.display = 'none';

    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', role);
    msgDiv.innerText = text;
    chatInner.appendChild(msgDiv);

    // Cuộn xuống cuối cùng
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function handleChat() {
    const query = userInput.value.trim();
    if (!query) return;

    // 1. Hiển thị tin nhắn của người dùng
    addMessage('user', query);
    userInput.value = '';

    // 2. Hiển thị trạng thái đang xử lý (Loading)
    const botLoadingMsg = "Đang tra cứu dữ liệu...";
    addMessage('bot', botLoadingMsg);
    const lastBotMsg = chatInner.lastChild;

    try {
        // 3. Gọi API đến Node.js Server
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();

        // 4. Cập nhật nội dung trả lời từ AI
        if (data.answer) {
            lastBotMsg.innerText = data.answer;
            
        } else {
            lastBotMsg.innerText = "Xin lỗi, tôi gặp trục trặc khi kết nối.";
        }
    } catch (error) {
        lastBotMsg.innerText = "Lỗi kết nối server!";
        console.error(error);
    }
}

chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    handleChat();
});