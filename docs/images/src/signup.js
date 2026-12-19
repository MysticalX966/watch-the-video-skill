// Original artwork for ui-tips.mp4. The six detail shots form three before/after pairs.
let shot = 0;
function signup(seconds, portrait = false) {
  const id = `signup-${++shot}`;
  const step = seconds < 3.1 ? 0 : seconds < 7.2 ? 1 : seconds < 13 ? 2 : 3;
  const spaced = seconds >= 4.8;
  const secondary = seconds >= 9.8;
  const readable = seconds >= 14.8;
  const gap = spaced ? 16 : 12;
  const body = 24 + 32 + gap;
  const leading = 20 * (readable ? 1.5 : 1.2);
  const field = body + leading * 2 + gap;
  const buttons = field + 48 + gap;
  const height = buttons + 48 + 24;
  const labels = ["", "Gap", "Primary", "Line height"];
  const values = ["", `${gap}px`, secondary ? "1" : "2", readable ? "1.5" : "1.2"];
  const ink = "#261b4a";
  const fill = "#ff864b";
  const focus = "#8152de";
  const card = `
    <rect y="9" width="320" height="${height}" rx="24" fill="#281349" opacity=".2"/>
    <rect width="320" height="${height}" rx="24" fill="#fffcfa"/>
    <g transform="translate(24 24)" fill="none" stroke="${focus}" stroke-width="3" stroke-linejoin="round">
      <rect y="5" width="32" height="23" rx="5"/><path d="M1 8L16 19L31 8"/>
    </g>
    <text x="72" y="51" font-size="33" letter-spacing="-.9">Sign up</text>
    <g font-weight="500" font-size="20" fill="#504669">
      <text x="24" y="${body + leading / 2 + 7}">Get a fresh UI tip in your</text>
      <text x="24" y="${body + leading * 1.5 + 7}">inbox every Friday.</text>
    </g>
    <rect x="24" y="${field}" width="272" height="48" fill="#f6f3fc" stroke="#b9afcd" stroke-width="2" rx="9"/>
    <text x="40" y="${field + 31}" font-size="20" font-weight="500" fill="#625877">Email address</text>
    <g transform="translate(24 ${buttons})">
      <rect width="${(272-gap)/2}" height="48" rx="9" fill="${fill}"/>
      <rect x="${(272+gap)/2}" width="${(272-gap)/2}" height="48" rx="9"
        fill="${secondary ? '#fff' : fill}" stroke="${secondary ? '#ad9fc9' : fill}" stroke-width="${secondary ? 2 : 0}"/>
      <g font-size="21" text-anchor="middle">
        <text x="${(272-gap)/4}" y="31">Sign up</text>
        <text x="${272-(272-gap)/4}" y="31">Cancel</text>
      </g>
    </g>
    ${step === 1 ? [body, field, buttons].map(y => `
      <rect x="24" y="${y-gap}" width="272" height="${gap}" fill="${focus}" opacity=".32"/>
      <path d="M274 ${y-gap}h12m-6 0v${gap}m-6 0h12" stroke="${focus}" stroke-width="3"/>`).join("") : ""}
    ${step === 2 ? `<rect x="162" y="${buttons-6}" width="140" height="60" fill="none" stroke="${focus}" stroke-width="4" rx="14"/>` : ""}
    ${step === 3 ? `<rect x="18" y="${body-5}" width="284" height="${leading*2+10}" fill="none" stroke="${focus}" stroke-width="4" rx="8"/>
      <path d="M278 ${body+leading/2}h12m-6 0v${leading}m-6 0h12" stroke="${focus}" stroke-width="3"/>` : ""}`;
  const width = portrait ? 360 : 640;
  const h = portrait ? 660 : 360;
  return `<svg viewBox="0 0 ${width} ${h}" xmlns="http://www.w3.org/2000/svg"
    font-family="Segoe UI, sans-serif" font-weight="700" fill="${ink}" preserveAspectRatio="xMidYMid slice">
    <defs>
      <linearGradient id="${id}" x2="100%" y2="80%">
        <stop stop-color="#ffbd78"/><stop offset=".33" stop-color="#ff9f80"/>
        <stop offset=".69" stop-color="#c895dd"/><stop offset="1" stop-color="#8773df"/>
      </linearGradient>
      <pattern id="${id}-dots" width="16" height="16" patternUnits="userSpaceOnUse">
        <circle cx="8" cy="8" r="1.4" fill="#fff" opacity=".42"/>
      </pattern>
    </defs>
    <rect width="100%" height="100%" fill="url(#${id})"/>
    <rect width="100%" height="100%" fill="url(#${id}-dots)"/>
    <g transform="translate(${portrait ? 20 : 292} ${portrait ? 158 : 176-height/2})">${card}</g>
    ${portrait ? `<text x="180" y="118" text-anchor="middle" font-size="62" letter-spacing="-3">3 UI fixes</text>` :
      step === 0 ? `<text x="146" y="135" text-anchor="middle" font-size="65" letter-spacing="-3">3 UI fixes</text>` :
      `<g text-anchor="middle">
        <text x="146" y="143" font-size="44" letter-spacing="-1.5">${labels[step]}</text>
        <text x="146" y="230" font-size="94" letter-spacing="-4">${values[step]}</text>
      </g>`}
    ${spaced && step === 1 ? `<text x="146" y="284" text-anchor="middle" font-size="32">8px grid</text>` : ""}
    ${!portrait ? [1,2,3].map(n => `<rect x="${11+n*56}" y="308" rx="5" width="46" height="10"
      fill="${ink}" opacity="${n <= step ? 1 : .22}"/>`).join("") : ""}
  </svg>`;
}
