import React, { useState, useRef } from "react";
import "bootstrap-icons/font/bootstrap-icons.css";

const FLASK = "http://192.168.1.111:5000";  // your actual IP

const Detection = () => {
  const [selected,  setSelected]  = useState(null);
  const [textInput, setTextInput] = useState("");
  const [audioFile, setAudioFile] = useState(null);
  const [result,    setResult]    = useState(null);
  const [loading,   setLoading]   = useState(false);
  const [error,     setError]     = useState(null);

  const cards = [
    { title: "Text Scam Analysis",  icon: "bi-fonts",      id: "text"  },
    { title: "Image AI Detection",  icon: "bi-card-image", id: "image" },
    { title: "Voice Scam Analysis", icon: "bi-soundwave",  id: "audio" },
    { title: "AI Assistant",        icon: "bi-robot",      id: "ai"    },
  ];

  const reset = () => {
    setSelected(null); setResult(null);
    setError(null); setTextInput(""); setAudioFile(null);
  };

  const handleTextSubmit = async () => {
    if (!textInput.trim()) return;
    setLoading(true); setError(null); setResult(null);
    try {
      const res  = await fetch(`${FLASK}/predict_text`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ text: textInput }),
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setResult(data);
    } catch (e) {
      setError("❌ " + e.message);
    } finally { setLoading(false); }
  };

  const handleAudioSubmit = async () => {
    if (!audioFile) return;
    setLoading(true); setError(null); setResult(null);
    try {
      const form = new FormData();
      form.append("audio", audioFile);
      const res  = await fetch(`${FLASK}/upload_audio`, { method: "POST", body: form });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setResult(data);
    } catch (e) {
      setError("❌ " + e.message);
    } finally { setLoading(false); }
  };

  const ResultCard = ({ data }) => {
    const isScam = data.result?.toLowerCase().includes("scam") ||
                   data.result?.toLowerCase().includes("suspicious") ||
                   data.verdict?.toLowerCase().includes("generated") ||
                   data.verdict?.toLowerCase().includes("manipulated");
    return (
      <div className="mt-6 p-6 rounded-2xl bg-white/5 border border-cyan-400/30 text-left">
        {data.result && (
          <p className={`text-xl font-bold mb-2 ${isScam ? "text-red-400" : "text-green-400"}`}>
            {data.result}
          </p>
        )}
        {data.verdict && (
          <>
            <p className={`text-xl font-bold mb-1 ${isScam ? "text-red-400" : "text-green-400"}`}>
              {data.verdict}
            </p>
            <p className="text-sm text-white/50 mb-3">
              Confidence: <span className="text-cyan-400">{data.confidence}%</span>
              &nbsp;|&nbsp;Risk: <span className={`capitalize font-medium ${
                data.risk_level === "high" ? "text-red-400" :
                data.risk_level === "medium" ? "text-yellow-400" : "text-green-400"
              }`}>{data.risk_level}</span>
            </p>
            {data.reasons?.map((r, i) => (
              <div key={i} className="mb-2">
                <p className="text-sm text-cyan-300 font-medium">• {r.title}</p>
                <p className="text-sm text-white/50 ml-3">{r.detail}</p>
              </div>
            ))}
            {data.suggestion && (
              <div className="mt-3 p-3 rounded-xl bg-white/5 border border-cyan-400/20">
                <p className="text-sm text-cyan-300 font-medium">{data.suggestion.title}</p>
                <p className="text-sm text-white/50">{data.suggestion.body}</p>
              </div>
            )}
            {data.ml_note && (
              <p className="text-xs text-white/30 mt-2 italic">{data.ml_note}</p>
            )}
          </>
        )}
        {data.user_input && (
          <p className="text-sm text-white/40 mt-2">
            Analysed: <span className="text-white/60">{data.user_input}</span>
          </p>
        )}
        {data.score !== undefined && !data.verdict && (
          <p className="text-sm text-white/50 mt-1">
            Score: <span className="text-cyan-400">{data.score}%</span>
            &nbsp;|&nbsp;Confidence: <span className="text-cyan-400">{data.confidence}%</span>
          </p>
        )}
        {data.reason && <p className="text-sm text-white/50 mt-2">{data.reason}</p>}
        {data.actions?.length > 0 && (
          <ul className="mt-3 space-y-1">
            {data.actions.map((a, i) => (
              <li key={i} className="text-sm text-white/60">• {a}</li>
            ))}
          </ul>
        )}
      </div>
    );
  };

  const TextPanel = () => (
    <div className="mt-8 max-w-xl mx-auto">
      <h3 className="text-lg font-semibold text-white mb-4">Paste suspicious text</h3>
      <textarea
        className="w-full h-36 p-4 rounded-xl bg-white/5 border border-cyan-400/30
                   text-white placeholder-white/30 focus:outline-none focus:border-cyan-400 resize-none"
        placeholder="E.g. You have won a prize, click here to claim..."
        value={textInput}
        onChange={e => setTextInput(e.target.value)}
      />
      <button
        onClick={handleTextSubmit}
        disabled={loading || !textInput.trim()}
        className="mt-3 px-6 py-2 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-40
                   rounded-xl text-white font-medium transition"
      >
        {loading ? "Analysing…" : "Analyse Text"}
      </button>
    </div>
  );

  const AudioPanel = () => (
    <div className="mt-8 max-w-xl mx-auto">
      <h3 className="text-lg font-semibold text-white mb-2">Upload audio file</h3>
      <p className="text-white/40 text-sm mb-4">
        Upload a <span className="text-cyan-400">.wav</span> or <span className="text-cyan-400">.flac</span> file.
      </p>
      <input type="file" accept="audio/*"
        onChange={e => setAudioFile(e.target.files[0])}
        className="text-white/70 mb-4"
      />
      <button
        onClick={handleAudioSubmit}
        disabled={loading || !audioFile}
        className="mt-3 px-6 py-2 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-40
                   rounded-xl text-white font-medium transition"
      >
        {loading ? "Uploading…" : "Analyse Audio"}
      </button>
    </div>
  );

  const ImagePanel = () => {
    const [imgFile,    setImgFile]    = useState(null);
    const [preview,    setPreview]    = useState(null);
    const [imgLoading, setImgLoading] = useState(false);
    const [imgResult,  setImgResult]  = useState(null);
    const [imgError,   setImgError]   = useState(null);
    const fileRef = useRef();

    const onFile = (e) => {
      const f = e.target.files[0]; if (!f) return;
      setImgFile(f); setImgResult(null); setImgError(null);
      const rd = new FileReader();
      rd.onload = ev => setPreview(ev.target.result);
      rd.readAsDataURL(f);
    };

    const analyse = async () => {
      if (!imgFile) return;
      setImgLoading(true); setImgResult(null); setImgError(null);
      try {
        const form = new FormData();
        form.append("image", imgFile);
        // ✅ NO credentials here
        const res  = await fetch(`${FLASK}/analyze_image`, { method: "POST", body: form });
        const data = await res.json();
        if (data.error) throw new Error(data.error);
        setImgResult(data);
      } catch (e) {
        setImgError("❌ " + e.message);
      }
      setImgLoading(false);
    };

    return (
      <div className="mt-8 max-w-xl mx-auto">
        <h3 className="text-lg font-semibold text-white mb-4">Upload image to analyse</h3>
        <div
          onClick={() => fileRef.current.click()}
          className="w-full p-6 rounded-xl border-2 border-dashed border-cyan-400/30
                     hover:border-cyan-400 transition cursor-pointer flex flex-col
                     items-center justify-center gap-2 bg-white/5 mb-4 min-h-[120px]"
        >
          {preview
            ? <img src={preview} alt="preview" className="max-h-40 rounded-lg" />
            : <>
                <i className="bi bi-image text-4xl text-cyan-400/60"></i>
                <p className="text-white/40 text-sm">Click to upload image</p>
              </>
          }
        </div>
        <input ref={fileRef} type="file" accept="image/*" className="hidden" onChange={onFile} />
        <button
          onClick={analyse}
          disabled={imgLoading || !imgFile}
          className="px-6 py-2 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-40
                     rounded-xl text-white font-medium transition"
        >
          {imgLoading ? "Detecting…" : "Detect Image"}
        </button>
        {imgError  && <p className="mt-4 text-red-400 text-sm">{imgError}</p>}
        {imgResult && <ResultCard data={imgResult} />}
      </div>
    );
  };

  const AIPanel = () => {
    const [msgs,   setMsgs]  = useState([
      { role: "assistant", text: "Hi! Main TrustGuard AI hoon 🛡️ Scam, fraud ya online safety ke baare mein kuch bhi pucho!" }
    ]);
    const [input,  setInput]  = useState("");
    const [aiLoad, setAiLoad] = useState(false);
    const bottomRef = useRef();

    const send = async () => {
      if (!input.trim() || aiLoad) return;
      const userMsg = input.trim(); setInput("");
      setMsgs(m => [...m, { role: "user", text: userMsg }]);
      setAiLoad(true);
      try {
        // ✅ Now calls Flask /chat instead of Anthropic directly
        const history = msgs.map(m => ({
          role: m.role === "assistant" ? "assistant" : "user",
          content: m.text,
        }));
        history.push({ role: "user", content: userMsg });

        const res = await fetch(`${FLASK}/chat`, {
          method:  "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ messages: history }),
        });
        const d = await res.json();
        const reply = d.reply || "Sorry, response nahi aaya.";
        setMsgs(m => [...m, { role: "assistant", text: reply }]);
      } catch {
        setMsgs(m => [...m, { role: "assistant", text: "Network error. Check your connection." }]);
      }
      setAiLoad(false);
      setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: "smooth" }), 100);
    };

    return (
      <div className="mt-8 max-w-xl mx-auto">
        <h3 className="text-lg font-semibold text-white mb-4">Chat with TrustGuard AI</h3>
        <div className="h-72 overflow-y-auto flex flex-col gap-3 mb-4 p-3
                        rounded-xl bg-white/5 border border-cyan-400/20">
          {msgs.map((m, i) => (
            <div key={i} className={`max-w-[80%] px-4 py-2 rounded-2xl text-sm leading-relaxed
              ${m.role === "user"
                ? "self-end bg-cyan-500/20 border border-cyan-400/25 text-cyan-100"
                : "self-start bg-white/5 border border-white/10 text-white/80"
              }`}>
              {m.text}
            </div>
          ))}
          {aiLoad && <div className="self-start text-cyan-400/60 text-sm px-2">Typing…</div>}
          <div ref={bottomRef} />
        </div>
        <div className="flex gap-2">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === "Enter" && send()}
            placeholder="Kuch bhi pucho scam ke baare mein…"
            className="flex-1 px-4 py-2 rounded-xl bg-white/5 border border-cyan-400/30
                       text-white placeholder-white/30 focus:outline-none focus:border-cyan-400"
          />
          <button
            onClick={send}
            disabled={aiLoad || !input.trim()}
            className="px-4 py-2 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-40 rounded-xl text-white transition"
          >
            <i className="bi bi-send"></i>
          </button>
        </div>
      </div>
    );
  };

  return (
    <section id="detect" className="py-24 px-6 text-center">
      <div className="mb-16 flex flex-col items-center">
        <p className="text-xs tracking-[4px] text-cyan-400 mb-2">SELECT</p>
        <h2 className="flow-heading text-3xl md:text-4xl font-bold mb-3">DETECTION METHOD</h2>
        <div className="w-24 h-[2px] bg-gradient-to-r from-transparent via-cyan-400 to-transparent"></div>
      </div>
      {!selected && (
        <div className="grid md:grid-cols-4 gap-10">
          {cards.map((item) => (
            <div
              key={item.id}
              onClick={() => { setSelected(item.id); setResult(null); setError(null); }}
              className="cursor-pointer p-8 rounded-2xl bg-white/5 backdrop-blur-lg
                         border border-cyan-400/20 hover:border-cyan-400
                         hover:shadow-[0_0_40px_rgba(0,212,255,0.3)]
                         transition hover:-translate-y-2"
            >
              <i className={`bi ${item.icon} text-4xl text-cyan-400 mb-6 block`}></i>
              <h3 className="text-lg font-semibold text-white">{item.title}</h3>
            </div>
          ))}
        </div>
      )}
      {selected && (
        <div>
          <button
            onClick={reset}
            className="mb-6 px-4 py-2 bg-cyan-500/20 hover:bg-cyan-500/40
                       border border-cyan-400/30 rounded-xl text-cyan-300 transition"
          >
            ← Back
          </button>
          {selected === "text"  && <TextPanel />}
          {selected === "audio" && <AudioPanel />}
          {selected === "image" && <ImagePanel />}
          {selected === "ai"    && <AIPanel />}
          {(selected === "text" || selected === "audio") && error && (
            <p className="mt-4 text-red-400 text-sm">{error}</p>
          )}
          {(selected === "text" || selected === "audio") && result && (
            <ResultCard data={result} />
          )}
        </div>
      )}
    </section>
  );
};

export default Detection;