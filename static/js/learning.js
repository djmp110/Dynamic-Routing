(async function learning() {
  const lessons = await API.get("/api/learning/lessons");
  const list = document.getElementById("lessonList");
  const body = document.getElementById("lessonBody");

  function show(lesson) {
    body.innerHTML = `
      <h2 class="text-xl font-bold mb-3">${lesson.title}</h2>
      <div class="prose prose-invert text-sm space-y-3">${lesson.html}</div>
      ${lesson.quiz ? `<div class="mt-6 border-t border-slate-700 pt-4">
        <h4 class="font-semibold mb-2">Knowledge Check</h4>
        ${lesson.quiz.map((q, i) => `
          <div class="mb-3">
            <p>${i+1}. ${q.q}</p>
            ${q.options.map((o, j) =>
              `<label class="block text-xs"><input type="radio" name="q${i}"
                value="${j}" onchange="checkQuiz('${lesson.id}', ${i}, ${j}, ${q.answer})"/>
                ${o}</label>`).join("")}
          </div>`).join("")}
      </div>` : ""}`;
  }

  lessons.forEach(l => {
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = "#"; a.textContent = l.title; a.className = "hover:text-blue-400";
    a.onclick = e => { e.preventDefault(); show(l); };
    li.appendChild(a); list.appendChild(li);
  });
  if (lessons.length) show(lessons[0]);
})();

function checkQuiz(lessonId, qIdx, choice, answer) {
  const ok = choice === answer;
  alert(ok ? "✓ Correct!" : "✗ Try again");
}