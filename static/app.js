/**
 * Jarvis — Chat UI Logic
 * WebSocket connection, message rendering, and markdown support.
 */

let ws = null;
let isConnected = false;

// --- WebSocket Connection ---

function connect() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    ws = new WebSocket(`${protocol}//${window.location.host}/ws/chat`);

    ws.onopen = () => {
        isConnected = true;
        setStatus('Ready', false);
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);

        if (data.type === 'status') {
            setStatus(`${data.agent} is thinking...`, true);
        } else if (data.type === 'response') {
            removeThinking();
            addAIMessage(data.text, data.agent, data.time_taken);
            setStatus('Ready', false);
        } else if (data.type === 'error') {
            removeThinking();
            addAIMessage(data.text, 'Error', 0);
            setStatus('Ready', false);
        }
    };

    ws.onclose = () => {
        isConnected = false;
        setStatus('Disconnected', false);
        // Reconnect after 3 seconds
        setTimeout(connect, 3000);
    };

    ws.onerror = () => {
        setStatus('Connection error', false);
    };
}

// --- Status ---

function setStatus(text, thinking) {
    const dot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    statusText.textContent = text;

    if (thinking) {
        dot.classList.add('thinking');
    } else {
        dot.classList.remove('thinking');
    }
}

// --- Messages ---

function sendMessage() {
    const input = document.getElementById('messageInput');
    const text = input.value.trim();
    if (!text || !isConnected) return;

    // Clear welcome message
    const welcome = document.querySelector('.welcome-message');
    if (welcome) welcome.remove();

    // Add user message
    addUserMessage(text);

    // Show thinking indicator
    showThinking();

    // Send to server
    ws.send(JSON.stringify({ text }));

    // Clear input
    input.value = '';
    input.style.height = 'auto';
}

function sendQuick(text) {
    document.getElementById('messageInput').value = text;
    sendMessage();
}

function addUserMessage(text) {
    const messages = document.getElementById('messages');
    const div = document.createElement('div');
    div.className = 'message message-user';
    div.innerHTML = `<div class="message-content">${escapeHtml(text)}</div>`;
    messages.appendChild(div);
    scrollToBottom();
}

function addAIMessage(text, agent, timeTaken) {
    const messages = document.getElementById('messages');
    const div = document.createElement('div');
    div.className = 'message message-ai';

    const timeStr = timeTaken > 0 ? `<span class="time">• ${timeTaken}s</span>` : '';

    div.innerHTML = `
        <div class="agent-badge">${agent} ${timeStr}</div>
        <div class="message-content">${renderMarkdown(text)}</div>
    `;
    messages.appendChild(div);
    scrollToBottom();
}

function showThinking() {
    const messages = document.getElementById('messages');
    const div = document.createElement('div');
    div.className = 'thinking-indicator';
    div.id = 'thinkingIndicator';
    div.innerHTML = `
        <div class="thinking-dots">
            <span></span><span></span><span></span>
        </div>
        Jarvis is thinking...
    `;
    messages.appendChild(div);
    scrollToBottom();
}

function removeThinking() {
    const el = document.getElementById('thinkingIndicator');
    if (el) el.remove();
}

function scrollToBottom() {
    const container = document.getElementById('chatContainer');
    container.scrollTop = container.scrollHeight;
}

// --- Markdown Rendering ---

function renderMarkdown(text) {
    if (!text) return '';

    let html = escapeHtml(text);

    // Code blocks (```...```)
    html = html.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
        return `<pre><code>${code.trim()}</code></pre>`;
    });

    // Inline code
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

    // Bold
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // Italic
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');

    // Links
    html = html.replace(/\[(.+?)\]\((.+?)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');

    // Unordered lists
    html = html.replace(/^[\s]*[-•]\s+(.+)$/gm, '<li>$1</li>');
    html = html.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');

    // Numbered lists
    html = html.replace(/^\d+\.\s+(.+)$/gm, '<li>$1</li>');

    // Headers
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
    html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');

    // Line breaks → paragraphs
    html = html.replace(/\n\n/g, '</p><p>');
    html = html.replace(/\n/g, '<br>');
    html = `<p>${html}</p>`;

    // Clean up empty paragraphs
    html = html.replace(/<p>\s*<\/p>/g, '');

    return html;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// --- Input Handling ---

document.addEventListener('DOMContentLoaded', () => {
    connect();

    const input = document.getElementById('messageInput');

    // Auto-resize textarea
    input.addEventListener('input', () => {
        input.style.height = 'auto';
        input.style.height = Math.min(input.scrollHeight, 120) + 'px';
    });

    // Send on Enter (Shift+Enter for newline)
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
});
