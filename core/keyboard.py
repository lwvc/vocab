import base64
import streamlit as st

def bind_review_keyboard_controls():
    js_code = """
    if (!window.reviewKeydownBound) {
        document.addEventListener('keydown', function(e) {
            try {
                const tag = (e.target && e.target.tagName) || "";
                if (tag === "INPUT" || tag === "TEXTAREA") return;

                let btns = Array.from(document.querySelectorAll('button'));
                
                if (e.key === 'ArrowDown' || e.key === 'ArrowRight') {
                    let nextBtn = btns.find(b => b.textContent && b.textContent.includes('下一個'));
                    if (nextBtn && !nextBtn.disabled) nextBtn.click();
                } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') {
                    let prevBtn = btns.find(b => b.textContent && b.textContent.includes('上一個'));
                    if (prevBtn && !prevBtn.disabled) prevBtn.click();
                } else if (e.key === ' ') {
                    let flipBtn = btns.find(b => b.textContent && b.textContent.includes('點擊顯示中文'));
                    if (flipBtn) { e.preventDefault(); flipBtn.click(); }
                }
            } catch (err) {
                console.error("Keyboard bind error:", err);
            }
        });
        window.reviewKeydownBound = true;
    }
    """
    b64_js = base64.b64encode(js_code.encode("utf-8")).decode("utf-8")
    st.markdown(
        f'<img src="dummy.jpg" onerror="try {{ const s = document.createElement(\'script\'); s.text = decodeURIComponent(escape(atob(\'{b64_js}\'))); document.head.appendChild(s); }} catch(e) {{}}" style="display:none;">',
        unsafe_allow_html=True
    )