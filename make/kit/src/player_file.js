import { Output, Mp4OutputFormat, BufferTarget, CanvasSource, AudioBufferSource, canEncodeAudio, QUALITY_HIGH } from "mediabunny";
// player_file.js — play / pause / seek + two exports: Fast Draft 480p (clock + DRAFT on the picture, one look per frame) and Full Export 1080p (clean).
// One export runs at a time; Cancel stops it. Each export sets its own size and quality, and the draft marks are drawn on a separate canvas, never on the stage.
// usage: import { player } from "./player.js"; player(stage, renderAt, DURATION, { name: "my-video" });
// The page renders in the browser, so the user exports the MP4 themselves (best in desktop Chrome).
export function player(stage, renderAt, DUR, { fps = 30, name = "video", audio = null, W = 1080, H = 1920, previewScale = .5 } = {}) {
  const css = `html,body{margin:0;height:100%;background:#111;overflow:hidden}
#wrap{height:100vh;height:100dvh;display:flex;flex-direction:column;align-items:center;gap:8px;padding:8px 0;box-sizing:border-box;background:#111;font:14px system-ui,sans-serif;color:#dde}
#top,#pl{flex:none;width:min(560px,94vw)}#top .row,#pl .row{display:flex;gap:8px;align-items:center;justify-content:center}
#wrap button{border:0;border-radius:8px;padding:10px 12px;font:600 14px system-ui,sans-serif;background:#2a3242;color:#fff;cursor:pointer}#wrap button:disabled{opacity:.35;cursor:default}
#wrap #ex,#wrap #dr,#wrap #dl{flex:1;padding:12px 6px;font-size:16px;line-height:1.2;background:#ffb000;color:#111}#wrap #dr{background:#7cc4ff}#wrap #dl{background:#22c55e}#wrap button small{display:block;font-weight:600;font-size:12px}#wrap #cx{flex:1;background:#d63a3a}#top .row+.row:has(button:not([hidden])){margin-top:8px}[hidden]{display:none!important}
#top .bar{height:6px;background:#2a3242;border-radius:3px;overflow:hidden;margin-top:6px}#top .bar i{display:block;height:100%;width:0;background:#ffb000}
#msg:not(:empty){margin-top:4px;text-align:center}
#stagebox{flex:1;min-height:0;width:100%;display:flex;justify-content:center;align-items:center}
#out{display:block;aspect-ratio:9/16;height:100%;width:auto;max-width:96vw;object-fit:contain;border-radius:10px;cursor:pointer}
#sk{flex:1;min-width:0}#tm{white-space:nowrap}
#wrap:fullscreen #pl,#wrap:fullscreen #top{display:none}`;
  document.head.insertAdjacentHTML("beforeend", `<style>${css}</style>`);
  const top = document.createElement("div"); top.id = "top";
  top.innerHTML = `<div class="row"><button id="dr">Fast Draft<small>480p · to check</small></button><button id="ex">Full Export<small>1080p · to upload</small></button></div><div class="row"><button id="cx" hidden>✕ Cancel</button><button id="dl" hidden></button></div><div class="bar"><i></i></div><div id="msg"></div>`;
  const ui = document.createElement("div"); ui.id = "pl";
  ui.innerHTML = `<div class="row"><button id="pp">Play</button><button id="rs">Restart</button><input id="sk" type="range" min="0" max="${DUR}" step="0.01" value="0"><span id="tm">0:00</span><button id="fs">⛶</button></div>`;
  const wrap = document.createElement("div"); wrap.id = "wrap"; document.body.prepend(wrap);
  const box = document.createElement("div"); box.id = "stagebox"; box.append(stage.canvas); wrap.append(top, box, ui);
  const $ = id => wrap.querySelector("#" + id), msg = $("msg"), bar = top.querySelector(".bar i");
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  stage.setSize(Math.round(W * previewScale), Math.round(H * previewScale));
  const snd = audio ? new Audio(audio) : null;
  const play = on => { playing = on; $("pp").textContent = on ? "Pause" : "Play"; if (!snd) return; if (on) { snd.currentTime = t; snd.play().catch(() => {}); } else snd.pause(); };
  let t = 0, playing = false, last = performance.now(), busy = false, stop = false, mp4 = null, file = "";
  let hqT = 0; const show = () => { renderAt(t, 1); clearTimeout(hqT); if (!playing && !busy) hqT = setTimeout(() => { if (!playing && !busy) renderAt(t, window.HQ || 1); }, 260); $("sk").value = t; $("tm").textContent = `${fmt(t)} / ${fmt(DUR)}`; };
  const loop = now => { requestAnimationFrame(loop); if (busy) return; if (playing) { if (snd && !snd.paused && !snd.ended) t = snd.currentTime; else t += (now - last) / 1000; if (t >= DUR) { t = 0; play(true); } show(); } last = now; };
  requestAnimationFrame(loop);
  $("pp").onclick = () => { if (!busy) play(!playing); };
  const fill = () => document.fullscreenElement ? document.exitFullscreen() : wrap.requestFullscreen().catch(() => {});
  $("fs").onclick = e => { e.target.blur(); fill(); };
  stage.canvas.onclick = () => { if (!busy) play(!playing); };
  addEventListener("keydown", e => { if (e.key === "f" || e.key === "F") fill(); if (e.code === "Space") { e.preventDefault(); if (!busy) play(!playing); } });
  $("rs").onclick = () => { t = 0; play(true); show(); };
  $("sk").oninput = e => { play(false); t = +e.target.value; show(); };
  const DW = 480, DH = 854;
  const lockUI = on => { for (const id of ["ex", "dr", "pp", "rs", "sk"]) $(id).disabled = on; $("cx").hidden = !on; $("cx").disabled = false; };
  const marks = (g, s) => { g.save(); g.textAlign = "right"; g.textBaseline = "middle"; g.lineJoin = "round"; g.strokeStyle = "#000"; g.lineWidth = 5; g.font = "800 26px system-ui,sans-serif"; g.fillStyle = "#fff"; g.strokeText(fmt(s), DW - 16, 62); g.fillText(fmt(s), DW - 16, 62); g.font = "800 17px system-ui,sans-serif"; g.fillStyle = "#ff5a4a"; g.strokeText("DRAFT", DW - 16, 88); g.fillText("DRAFT", DW - 16, 88); g.restore(); };
  const breathe = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); }); /* lets a tap on Cancel through; not slowed in a background tab */
  const exportMP4 = async draft => {
    if (busy) return; play(false); busy = true; stop = false; clearTimeout(hqT); lockUI(true); mp4 = null; $("dl").hidden = true; bar.style.width = "0"; msg.textContent = "Loading encoder…";
    let lock = null, out = null; const what = draft ? "Draft" : "Full export"; try { lock = await navigator.wakeLock?.request("screen"); } catch (e) {}
    try {
      if (!("VideoEncoder" in window)) throw new Error("this browser can't encode video. Open the page in Chrome.");
      const w = draft ? DW : W, h = draft ? DH : H; stage.setSize(w, h);
      let pic = stage.canvas, g = null; if (draft) { pic = document.createElement("canvas"); pic.width = w; pic.height = h; g = pic.getContext("2d"); }
      out = new Output({ format: new Mp4OutputFormat(), target: new BufferTarget() });
      const src = new CanvasSource(pic, { codec: "avc", bitrate: QUALITY_HIGH }); out.addVideoTrack(src, { frameRate: fps }); let voice = null, asrc = null;
      if (audio) {
        const raw = await (await fetch(audio)).arrayBuffer();
        voice = await new OfflineAudioContext(1, 1, 48000).decodeAudioData(raw);
        const codec = (await canEncodeAudio("aac")) ? "aac" : "opus";
        asrc = new AudioBufferSource({ codec, bitrate: 192000 }); out.addAudioTrack(asrc);
      }
      await out.start();
      if (asrc) await asrc.add(voice);
      const N = Math.round(DUR * fps); let nq = draft ? 1 : window.HQ || 1; const t0 = performance.now(); let t1 = t0, ty = 0;
      for (let i = 0; i < N; i++) {
        if (stop) break;
        renderAt(i / fps, nq); if (g) { g.drawImage(stage.canvas, 0, 0, w, h); marks(g, i / fps); }
        if (i === 8) t1 = performance.now(); if (!draft && i === 24 && N > 200) { const ms = (performance.now() - t1) / 16; if (ms * N > 40 * 60e3) nq = Math.min(nq, 3); else if (ms * N > 25 * 60e3) nq = Math.min(nq, 5); }
        await src.add(i / fps, 1 / fps); bar.style.width = (100 * (i + 1) / N) + "%";
        if (i % 15 === 0) { const left = (performance.now() - t0) / (i + 1) * (N - i - 1) / 60e3; msg.textContent = `${what}: frame ${i + 1} of ${N} · about ${Math.max(1, Math.round(left))} min left. Keep this tab open.`; }
        if (performance.now() - ty > 80) { await breathe(); ty = performance.now(); }
      }
      if (stop) { await out.cancel(); bar.style.width = "0"; msg.textContent = `${what} cancelled.`; }
      else {
        await out.finalize(); mp4 = new Blob([out.target.buffer], { type: "video/mp4" }); file = name + (draft ? " DRAFT 480p" : "") + ".mp4";
        msg.textContent = `${what} ready (${(mp4.size / 1e6).toFixed(1)} MB). Save it before you start another one.`; $("dl").textContent = draft ? "✔ Save DRAFT 480p" : "✔ Save final 1080p"; $("dl").hidden = false;
      }
    } catch (e) { try { await out?.cancel(); } catch (_) {} msg.textContent = `${what} failed: ` + (e.message || e); }
    finally { try { await lock?.release(); } catch (e) {} stage.setSize(Math.round(W * previewScale), Math.round(H * previewScale)); busy = false; lockUI(false); show(); }
  };
  $("dr").onclick = () => exportMP4(true); $("ex").onclick = () => exportMP4(false);
  $("cx").onclick = () => { stop = true; $("cx").disabled = true; msg.textContent = "Stopping…"; };
  $("dl").onclick = async () => {
    if (!mp4) return;
    try { const d = window.claude && await window.claude.use("downloads"); if (d) { await d.save({ filename: file, data: mp4 }); msg.textContent = `Saved ${file}`; return; } } catch (e) { /* fall through to a plain link */ }
    const a = document.createElement("a"); a.href = URL.createObjectURL(mp4); a.download = file; a.click(); msg.textContent = `Saved ${file}`;
  };
  show();
}
