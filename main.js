/* Mo Moves site script. To receive quote requests by email, get a free access key at web3forms.com and paste it below. */
const FORM_KEY = "";
const PHONE = "+61404807294", EMAIL = "contact@momoves.com.au";
{
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const yr = $("#yr"); if (yr) yr.textContent = new Date().getFullYear();

  // mobile menu
  const b = $("#burger"), m = $("#menu");
  if (b) b.addEventListener("click", () => { const o = m.classList.toggle("open"); b.setAttribute("aria-expanded", o); });
  if (m) m.addEventListener("click", e => { if (e.target.closest("a")) { m.classList.remove("open"); b && b.setAttribute("aria-expanded", false); } });

  // count-up + reveal
  const io = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; io.unobserve(e.target);
    e.target.classList.add("in");
    const n = +e.target.dataset.n;
    if (n && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const t0 = performance.now(), step = t => { const k = Math.min(1, (t - t0) / 1400); e.target.textContent = Math.round(n * (1 - (1 - k) ** 3)).toLocaleString("en-AU"); if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }
  }), { threshold: .2 }) : null;
  if (io) { $$(".count").forEach(el => io.observe(el)); $$(".card,.why>div,.steps li,.mini,.ccard").forEach(el => { el.classList.add("reveal"); io.observe(el); }); }

  // move estimator
  const SIZES = {
    home: [["studio", "Studio", 2, 3], ["1", "1 bedroom", 2, 4], ["2", "2 bedrooms", 3, 5], ["3", "3 bedrooms", 4, 7], ["4", "4 bedrooms", 6, 8], ["5", "5+ bedrooms", 7, 10]],
    office: [["s", "Small (1 to 5 desks)", 3, 5], ["m", "Medium (6 to 15 desks)", 5, 8], ["l", "Large (16+ desks)", 8, 12]],
    items: [["1", "1 item", 1, 1.5], ["few", "2 to 5 items", 1.5, 3], ["many", "6+ items", 2.5, 4]]
  };
  SIZES.apartment = SIZES.home.slice(0, 5);
  const est = $("#est");
  if (est) {
    const size = $("#size"), half = x => Math.round(x * 2) / 2, fmt = x => (x % 1 ? x.toFixed(1) : x);
    let summary = "";
    const fill = keep => {
      const t = $("input[name=type]:checked", est).value, cur = size.value;
      size.innerHTML = SIZES[t].map(s => `<option value="${s[0]}">${s[1]}</option>`).join("");
      size.value = keep && SIZES[t].some(s => s[0] === cur) ? cur : SIZES[t][Math.min(2, SIZES[t].length - 1)][0];
    };
    const calc = () => {
      const t = $("input[name=type]:checked", est).value, s = SIZES[t].find(x => x[0] === size.value) || SIZES[t][0];
      let lo = s[2], hi = s[3]; const list = [];
      const st = t === "items" ? [.25, .5] : [.5, 1];
      if ($("#x-sfrom").checked) { lo += st[0]; hi += st[1]; list.push("Stairs or lift at pickup"); }
      if ($("#x-sto").checked) { lo += st[0]; hi += st[1]; list.push("Stairs or lift at drop-off"); }
      if ($("#x-pack").checked) { lo += Math.max(.5, s[2] * .3); hi += Math.max(1, s[3] * .35); list.push("Packing by our crew"); }
      if ($("#x-asm").checked) { lo += .5; hi += 1.5; list.push("Furniture assembly"); }
      lo = half(lo); hi = half(hi);
      const crew = s[3] >= 10 ? "3 or more movers" : s[3] >= 7 ? "3 movers" : "2 movers";
      $("#r-hours").textContent = `${fmt(lo)} to ${fmt(hi)} hours`;
      $("#r-crew").lastChild.textContent = `Truck and crew of ${crew}`;
      const inc = ["Furniture wrapped and protected", "Beds and tables taken apart and rebuilt", ...list];
      $("#r-list").innerHTML = inc.map(x => `<li><svg class="ic" viewBox="0 0 24 24"><path d="m5 12 5 5 9-10"/></svg>${x}</li>`).join("");
      summary = `${({ home: "House", apartment: "Apartment", office: "Office", items: "Furniture delivery" })[t]}, ${s[1]}${list.length ? ". " + list.join(", ") : ""}. Estimate ${fmt(lo)} to ${fmt(hi)} hours, ${crew}.`;
    };
    est.addEventListener("change", e => { if (e.target.name === "type") fill(); calc(); });
    fill(); calc();
    $("#r-go").addEventListener("click", () => { const d = $("#q-details"); if (d && !d.value) d.value = summary; });
  }

  // suburb search + map highlight
  const q = $("#subq");
  if (q) q.addEventListener("input", () => {
    const v = q.value.trim().toLowerCase();
    $$("#chiplist .chip").forEach(c => {
      const hit = !v || c.textContent.toLowerCase().includes(v);
      c.hidden = !hit;
      const d = $(`.dot[data-s="${c.dataset.s}"]`); if (d) d.classList.toggle("hl", !!v && hit);
    });
    $$("#chiplist .rgroup").forEach(g => g.hidden = !$$(".chip", g).some(c => !c.hidden));
  });
  $$("#chiplist .chip").forEach(c => {
    const d = () => $(`.dot[data-s="${c.dataset.s}"]`);
    c.addEventListener("mouseenter", () => d()?.classList.add("hl"));
    c.addEventListener("mouseleave", () => d()?.classList.remove("hl"));
  });
  $$(".dot").forEach(d => {
    const c = () => $(`#chiplist .chip[data-s="${d.dataset.s}"]`);
    d.addEventListener("mouseenter", () => c()?.classList.add("hl"));
    d.addEventListener("mouseleave", () => c()?.classList.remove("hl"));
  });

  // review carousel
  $$(".revs").forEach(s => {
    const t = $(".rtrack", s);
    const go = d => t.scrollBy({ left: d * (t.firstElementChild.offsetWidth + 16), behavior: "smooth" });
    $$(".rbtn", s).forEach(b => b.addEventListener("click", () => go(+b.dataset.d)));
    t.addEventListener("keydown", e => { if (e.key === "ArrowRight") go(1); if (e.key === "ArrowLeft") go(-1); });
  });

  // quote form
  const f = $("#qform");
  if (f) {
    const date = $("#q-date"); if (date) { const d = new Date(); date.min = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; }
    f.addEventListener("submit", async e => {
      e.preventDefault();
      const msg = $("#q-msg"), ph = $("#q-phone");
      if (!ph.value.trim() || ph.value.replace(/\D/g, "").length < 8) { ph.classList.add("bad"); ph.focus(); msg.textContent = "Please add a phone number so we can call you back."; return; }
      ph.classList.remove("bad");
      const v = id => $("#q-" + id).value.trim();
      const text = `Quote request from ${v("name") || "website"}\nPhone: ${v("phone")}\nEmail: ${v("email")}\nFrom: ${v("from")}\nTo: ${v("to")}\nDate: ${v("date")}\n${v("details")}`;
      if (FORM_KEY) {
        msg.textContent = "Sending...";
        try {
          const r = await fetch("https://api.web3forms.com/submit", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
            body: JSON.stringify({ access_key: FORM_KEY, subject: "New quote request - momoves.com.au", from_name: "Mo Moves website", message: text, name: v("name"), phone: v("phone"), email: v("email") }) });
          const j = await r.json();
          if (j.success) { f.reset(); msg.textContent = "Thanks! We have your request and will call you back soon."; return; }
        } catch (_) { }
      }
      const body = encodeURIComponent(text);
      msg.innerHTML = `Almost done. Send your details to us:<span class="sendto"><a class="btn" href="sms:${PHONE}?&body=${body}">Text it</a><a class="btn ghost" href="mailto:${EMAIL}?subject=Quote%20request&body=${body}">Email it</a><a class="btn ghost" href="tel:${PHONE}">Call 0404 807 294</a></span>`;
    });
  }
}
