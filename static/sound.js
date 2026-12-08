/* Lumina v6.0 — Unified Synthesizer & Focus Sound Engine (No lexical shadowing) */
(function() {
    if (window.LuminaAudio && window.LuminaAudio._unified) return;

    function isMutedStorage() {
        return localStorage.getItem('lumina_audio_muted') === 'true' ||
               localStorage.getItem('lumina_sound_enabled') === 'false';
    }

    window.LuminaAudio = {
        _unified: false,
        ctx: null,
        muted: isMutedStorage(),
        focusDrone: null,
        focusGain: null,
        isFocusPlaying: false,

        init() {
            if (!this.ctx) {
                const AudioContext = window.AudioContext || window.webkitAudioContext;
                if (AudioContext) this.ctx = new AudioContext();
            }
            if (this.ctx && this.ctx.state === 'suspended') {
                this.ctx.resume().catch(() => {});
            }
            return this.ctx;
        },

        isEnabled() {
            return !this.muted;
        },

        toggle() {
            this.muted = !this.muted;
            localStorage.setItem('lumina_audio_muted', this.muted ? 'true' : 'false');
            localStorage.setItem('lumina_sound_enabled', this.muted ? 'false' : 'true');
            if (this.muted) this.stopFocusSoundscape();
            this.updateToggleUI();
            if (!this.muted) this.playClick();
            return !this.muted;
        },

        toggleMute() {
            this.toggle();
            return this.muted;
        },

        updateToggleUI() {
            const btns = document.querySelectorAll('.sound-toggle-btn');
            btns.forEach(b => {
                b.textContent = this.muted ? '🔇' : '🔊';
                b.title = this.muted ? 'Enable Sound Effects' : 'Mute Sound Effects';
                b.setAttribute('aria-label', this.muted ? 'Unmute Audio' : 'Mute Audio');
            });
        },

        playTone(freq, duration, type = 'sine', volume = 0.1) {
            if (this.muted) return;
            const ctx = this.init();
            if (!ctx) return;
            try {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = type;
                osc.frequency.value = freq;
                gain.gain.setValueAtTime(volume, ctx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(ctx.currentTime + duration);
            } catch (e) {}
        },

        playClick() { this.playTone(680, 0.035, 'sine', 0.06); },
        playKey() { this.keyCorrect(); },
        keyCorrect() { this.playTone(900, 0.04, 'sine', 0.045); },
        playError() { this.keyWrong(); },
        keyWrong() { this.playTone(220, 0.1, 'sawtooth', 0.06); },

        comboChime(streak) {
            if (this.muted) return;
            const baseFreq = 523.25;
            const scale = [1.0, 1.125, 1.25, 1.5, 1.667, 2.0];
            const step = Math.min(scale.length - 1, Math.max(0, Math.floor(((streak || 10) - 10) / 15)));
            const freq = baseFreq * scale[step];
            this.playTone(freq, 0.12, 'triangle', 0.09);
            setTimeout(() => this.playTone(freq * 1.25, 0.15, 'sine', 0.06), 75);
        },

        gameStart() {
            this.playTone(523, 0.12);
            setTimeout(() => this.playTone(659, 0.12), 110);
            setTimeout(() => this.playTone(784, 0.2), 220);
        },

        gameWin() { this.playFanfare(); },
        gameLose() { this.playTone(320, 0.25, 'sawtooth', 0.08); },
        moveMade() { this.playTone(600, 0.06, 'sine', 0.05); },
        capture() {
            this.playTone(440, 0.08, 'square', 0.06);
            setTimeout(() => this.playTone(880, 0.12), 90);
        },
        notification() {
            this.playTone(800, 0.08);
            setTimeout(() => this.playTone(1000, 0.12), 90);
        },

        playSuccess() {
            if (this.muted) return;
            const notes = [523.25, 659.25, 783.99, 1046.50];
            notes.forEach((f, i) => setTimeout(() => this.playTone(f, 0.28, 'triangle', 0.1), i * 70));
        },

        playFanfare() {
            if (this.muted) return;
            const melody = [
                { f: 523.25, t: 0, d: 0.12 },
                { f: 523.25, t: 120, d: 0.12 },
                { f: 523.25, t: 240, d: 0.12 },
                { f: 659.25, t: 360, d: 0.24 },
                { f: 783.99, t: 580, d: 0.36 }
            ];
            melody.forEach(item => setTimeout(() => this.playTone(item.f, item.d, 'sine', 0.12), item.t));
        },

        toggleFocusSoundscape() {
            if (this.isFocusPlaying) {
                this.stopFocusSoundscape();
                return false;
            }
            this.startFocusSoundscape();
            return this.isFocusPlaying;
        },

        startFocusSoundscape() {
            if (this.muted) return;
            const ctx = this.init();
            if (!ctx) return;
            try {
                if (this.focusDrone) this.stopFocusSoundscape();
                const osc1 = ctx.createOscillator();
                const osc2 = ctx.createOscillator();
                const gain = ctx.createGain();
                osc1.type = 'sine';
                osc1.frequency.value = 216;
                osc2.type = 'sine';
                osc2.frequency.value = 220;
                gain.gain.setValueAtTime(0.001, ctx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.035, ctx.currentTime + 1.5);
                osc1.connect(gain);
                osc2.connect(gain);
                gain.connect(ctx.destination);
                osc1.start();
                osc2.start();
                this.focusDrone = { osc1, osc2 };
                this.focusGain = gain;
                this.isFocusPlaying = true;
            } catch (e) {}
        },

        stopFocusSoundscape() {
            if (!this.focusDrone) return;
            try {
                this.focusDrone.osc1.stop();
                this.focusDrone.osc2.stop();
                this.focusDrone.osc1.disconnect();
                this.focusDrone.osc2.disconnect();
            } catch (e) {}
            this.focusDrone = null;
            this.focusGain = null;
            this.isFocusPlaying = false;
        }
    };

    document.addEventListener('click', () => window.LuminaAudio.init(), { once: true });
    document.addEventListener('keydown', () => window.LuminaAudio.init(), { once: true });
    document.addEventListener('DOMContentLoaded', () => window.LuminaAudio.updateToggleUI());
})();
