/* 校园事务 AI 问答助手 —— 公共脚本 */

// 顶部导航激活状态
document.addEventListener("DOMContentLoaded", function () {
  var path = window.location.pathname.split("/").pop() || "index.html";
  var links = document.querySelectorAll(".nav-links a[data-nav]");
  links.forEach(function (a) {
    if ((a.getAttribute("data-nav") + ".html") === path) {
      a.classList.add("active");
    }
  });
});