/**
 * Lumina Celebration Confetti & Audio Sync Layer
 * Ensures unified window.LuminaAudio plus zero-dependency LuminaConfetti.
 */
(function() {
    if (window.LuminaAudio) {
        window.LuminaAudio._unified = true;
    }

    if (!window.LuminaConfetti) {
        window.LuminaConfetti = function() {
            const canvas = document.createElement('canvas');
            canvas.id = 'lumina-confetti-canvas';
            canvas.style.position = 'fixed';
            canvas.style.top = '0';
            canvas.style.left = '0';
            canvas.style.width = '100vw';
            canvas.style.height = '100vh';
            canvas.style.pointerEvents = 'none';
            canvas.style.zIndex = '99999';
            document.body.appendChild(canvas);

            const ctx = canvas.getContext('2d');
            const count = 75;
            const particles = [];
            const colors = ['#6366f1', '#a855f7', '#ec4899', '#3b82f6', '#10b981', '#f59e0b', '#38bdf8'];

            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;

            for (let i = 0; i < count; i++) {
                particles.push({
                    x: canvas.width / 2 + (Math.random() - 0.5) * 200,
                    y: canvas.height / 2,
                    vx: (Math.random() - 0.5) * 14,
                    vy: (Math.random() - 0.9) * 16 - 2,
                    size: Math.random() * 8 + 5,
                    color: colors[Math.floor(Math.random() * colors.length)],
                    rotation: Math.random() * 360,
                    rSpeed: (Math.random() - 0.5) * 12,
                    alpha: 1
                });
            }

            let animationFrame;
            function animate() {
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                let alive = 0;
                particles.forEach(p => {
                    p.x += p.vx;
                    p.y += p.vy;
                    p.vy += 0.35;
                    p.vx *= 0.98;
                    p.rotation += p.rSpeed;
                    p.alpha -= 0.012;

                    if (p.alpha > 0) {
                        alive++;
                        ctx.save();
                        ctx.translate(p.x, p.y);
                        ctx.rotate((p.rotation * Math.PI) / 180);
                        ctx.fillStyle = p.color;
                        ctx.globalAlpha = Math.max(0, p.alpha);
                        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
                        ctx.restore();
                    }
                });

                if (alive > 0) {
                    animationFrame = requestAnimationFrame(animate);
                } else {
                    cancelAnimationFrame(animationFrame);
                    canvas.remove();
                }
            }
            animate();
        };
    }

    document.addEventListener('DOMContentLoaded', () => {
        if (window.LuminaAudio) window.LuminaAudio.updateToggleUI();
    });
})();
