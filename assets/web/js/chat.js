/* 校园事务 AI 问答助手 —— 聊天页核心逻辑
 * - 调用后端 /api/chat（SSE 流式）
 * - 极简 Markdown 渲染（离线可用，不依赖 CDN）
 * - 会话记忆与清空
 */

(function () {
  "use strict";

  // ================= 极简 Markdown 渲染 =================
  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // 行内样式：**bold**  *italic*  `code`  [text](url)
  function inline(md) {
    var s = escapeHtml(md);
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>");
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    return s;
  }

  function renderMarkdown(text) {
    var lines = text.split(/\r?\n/);
    var html = [];
    var i = 0;

    function isTableRow(line) {
      return /^\s*\|.*\|\s*$/.test(line);
    }

    while (i < lines.length) {
      var line = lines[i];

      // 代码块
      if (/^\s*```/.test(line)) {
        i++;
        var code = [];
        while (i < lines.length && !/^\s*```/.test(lines[i])) {
          code.push(lines[i]);
          i++;
        }
        i++; // 跳过结束符
        html.push("<pre><code>" + escapeHtml(code.join("\n")) + "</code></pre>");
        continue;
      }

      // 表格：先收集相邻的表格行
      if (isTableRow(line) && i + 1 < lines.length && /^\s*\|?[\s:-|]+\|?\s*$/.test(lines[i + 1])) {
        var headerRow = line;
        i++; // 跳过分隔行
        i++;
        html.push("<table><thead>");
        html.push(renderTableRow(headerRow, "th"));
        html.push("</thead><tbody>");
        while (i < lines.length && isTableRow(lines[i])) {
          html.push(renderTableRow(lines[i], "td"));
          i++;
        }
        html.push("</tbody></table>");
        continue;
      }

      // 标题
      var h = line.match(/^(#{1,4})\s+(.*)$/);
      if (h) {
        var level = h[1].length;
        html.push("<h" + level + ">" + inline(h[2]) + "</h" + level + ">");
        i++;
        continue;
      }

      // 无序列表：按块收集
      if (/^\s*[-*]\s+/.test(line)) {
        html.push("<ul>");
        while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) {
          html.push("<li>" + inline(lines[i].replace(/^\s*[-*]\s+/, "")) + "</li>");
          i++;
        }
        html.push("</ul>");
        continue;
      }

      // 有序列表：按块收集
      if (/^\s*\d+[.)]\s+/.test(line)) {
        html.push("<ol>");
        while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) {
          html.push("<li>" + inline(lines[i].replace(/^\s*\d+[.)]\s+/, "")) + "</li>");
          i++;
        }
        html.push("</ol>");
        continue;
      }

      // 空行
      if (line.trim() === "") {
        i++;
        continue;
      }

      // 普通段落（合并连续非空行）
      var para = [];
      while (i < lines.length && lines[i].trim() !== "" && !/^\s*```/.test(lines[i]) && !isTableRow(lines[i])) {
        para.push(lines[i]);
        i++;
      }
      html.push("<p>" + inline(para.join(" ")) + "</p>");
    }
    return html.join("\n");
  }

  function renderTableRow(row, tag) {
    var cells = row
      .split("|")
      .map(function (c) { return c.trim(); })
      .filter(function (c, idx, arr) { return !(idx === 0 && c === "") && !(idx === arr.length - 1 && c === ""); });
    return "<tr>" + cells.map(function (c) { return "<" + tag + ">" + inline(c) + "</" + tag + ">"; }).join("") + "</tr>";
  }

  // ================= 聊天状态 =================
  var sessionId = "web_" + Math.random().toString(36).slice(2, 10);
  var chatWindow, inputBox, sendBtn, statusEl, stateInfo;
  var sending = false;

  function $(sel) { return document.querySelector(sel); }

  function appendMsg(html, cls) {
    var div = document.createElement("div");
    div.className = "msg " + cls;
    div.innerHTML = html;
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
    return div;
  }

  function setStatus(text) {
    if (statusEl) statusEl.textContent = text;
  }

  // ---------- SSE 流式请求 ----------
  function streamChat(message, botMsgEl) {
    return fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message, session_id: sessionId }),
    }).then(function (res) {
      if (!res.ok) throw new Error("HTTP " + res.status);
      var reader = res.body.getReader();
      var decoder = new TextDecoder("utf-8");
      var buffer = "";
      var accumulated = "";

      function processLine(line) {
        if (!line.startsWith("data:")) return;
        var payload = line.slice(5).trim();
        if (!payload) return;
        var evt;
        try { evt = JSON.parse(payload); } catch (e) { return; }
        if (evt.type === "start") {
          setStatus("正在思考…");
        } else if (evt.type === "delta") {
          accumulated += evt.content || "";
          botMsgEl.innerHTML = renderMarkdown(accumulated);
          chatWindow.scrollTop = chatWindow.scrollHeight;
        } else if (evt.type === "error") {
          botMsgEl.innerHTML = "<p>⚠️ " + escapeHtml(evt.content || "出错了") + "</p>";
        } else if (evt.type === "done") {
          setStatus("在线");
        }
      }

      function pump() {
        return reader.read().then(function (result) {
          if (result.done) {
            if (buffer.trim()) processLine(buffer);
            return;
          }
          buffer += decoder.decode(result.value, { stream: true });
          var lines = buffer.split("\n");
          buffer = lines.pop() || "";
          lines.forEach(processLine);
          return pump();
        });
      }

      return pump();
    }).catch(function (err) {
      botMsgEl.innerHTML = "<p>⚠️ 请求失败：" + escapeHtml(String(err)) + "</p>";
      setStatus("连接异常");
    });
  }

  // ---------- 发送 / 清空 ----------
  function sendMessage() {
    var message = inputBox.value.trim();
    if (!message || sending) return;
    sending = true;
    sendBtn.disabled = true;
    inputBox.value = "";
    inputBox.style.height = "auto";

    appendMsg(escapeHtml(message).replace(/\n/g, "<br>"), "human");
    var botMsgEl = appendMsg('<p class="thinking">正在思考…</p>', "bot");

    streamChat(message, botMsgEl).then(function () {
      sending = false;
      sendBtn.disabled = false;
    });
  }

  function clearChat() {
    if (!chatWindow.childElementCount) return;
    if (!confirm("确定清空当前对话及记忆吗？")) return;
    fetch("/api/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: "", session_id: sessionId }),
    }).catch(function () {});
    chatWindow.innerHTML = "";
    showSuggestions();
  }

  function showSuggestions() {
    var tips = [
      "学生证补办流程",
      "本学期开学时间",
      "宿舍问题找谁",
      "成绩问题咨询哪个部门",
      "新生入学注意事项",
    ];
    var box = document.createElement("div");
    box.className = "chat-suggestions";
    tips.forEach(function (t) {
      var chip = document.createElement("button");
      chip.className = "chip";
      chip.textContent = t;
      chip.addEventListener("click", function () {
        inputBox.value = t;
        broadcastRemoveSuggestions();
        sendMessage();
      });
      box.appendChild(chip);
    });
    chatWindow.appendChild(box);
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  function broadcastRemoveSuggestions() {
    var chips = chatWindow.querySelectorAll(".chat-suggestions");
    chips.forEach(function (c) { c.remove(); });
  }

  document.addEventListener("DOMContentLoaded", function () {
    chatWindow = $("#chatWindow");
    inputBox = $("#chatInput");
    sendBtn = $("#sendBtn");
    statusEl = $("#statusText");
    stateInfo = $("#stateInfo");

    if (!chatWindow || !inputBox || !sendBtn) return;
    if (stateInfo) stateInfo.textContent = "会话ID: " + sessionId;

    inputBox.addEventListener("input", function () {
      inputBox.style.height = "auto";
      inputBox.style.height = Math.min(inputBox.scrollHeight, 140) + "px";
    });
    inputBox.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });
    sendBtn.addEventListener("click", sendMessage);
    $("#clearBtn").addEventListener("click", clearChat);

    showSuggestions();
  });
})();