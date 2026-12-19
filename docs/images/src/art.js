const play = `<div class="play"><svg viewBox="0 0 40 40">
  <path fill="white" d="M10 6Q10 2 14 4L36 17Q40 20 36 23L14 36Q10 38 10 34Z"/>
</svg></div><div class="timeline"></div>`;

function frames(times) {
  return times.map(t => `<figure class="still">${signup(t + .5)}
    <time>0:${String(t).padStart(2, "0")}</time></figure>`).join("");
}

function wave(count) {
  return Array.from({length: count}, (_, i) => {
    const envelope = Math.sin(Math.PI * (i + 1) / count) ** .5;
    const peak = Math.abs(Math.sin(i * .36) * Math.cos(i * .93));
    return `<i style="height:${10 + 90 * envelope * peak}%"></i>`;
  }).join("");
}
