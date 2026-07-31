import streamlit as st


def render_landing():

    html = """
    <div id="landing-wrap">

        <div id="landing-float">
            <div id="landing-hex" onclick="enterApp()">
                <span>SS</span>
            </div>
        </div>

        <div class="landing-brand">SMARTSHELF</div>
        <div class="landing-hint">Tap the logo to enter</div>

    </div>

    <style>

        html, body {
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            background: linear-gradient(135deg, #0F172A 0%, #111827 50%, #1E293B 100%);
            font-family: 'Poppins', sans-serif;
        }

        #landing-wrap {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            width: 100vw;
            height: 100vh;
            transition: opacity .6s ease;
        }

        #landing-wrap.fade {
            opacity: 0;
        }

        /* Outer element only handles the gentle idle float.
           It is never touched during the zoom, so the zoom
           can never "snap" against it. */
        #landing-float {
            animation: floaty 3s ease-in-out infinite;
        }

        /* Inner element only handles the click-to-zoom scale.
           Separating this from the float animation means both
           transforms compose smoothly instead of fighting over
           the same CSS property. */
        #landing-hex {
            width: 4cm;
            height: 4cm;
            clip-path: polygon(25% 6.7%, 75% 6.7%, 100% 50%, 75% 93.3%, 25% 93.3%, 0% 50%);
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(145deg, rgba(255,255,255,.28), rgba(255,255,255,.08));
            border: 1px solid rgba(255,255,255,.18);
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 25px rgba(59,130,246,.35), 0 0 60px rgba(139,92,246,.25);
            cursor: pointer;
            transform-origin: center;
            transform: scale(1);
            will-change: transform;
            /* Only transform is animated here. Gradient backgrounds
               can't be smoothly interpolated by the browser between
               two different gradients, so that swap happens instantly
               via the .zoom class instead of being transitioned —
               trying to transition it was part of what made this
               feel less smooth before. */
            transition: transform 1.05s cubic-bezier(.16,1,.3,1);
        }

        #landing-hex:hover {
            transform: scale(1.06);
            box-shadow: 0 14px 40px rgba(59,130,246,.5);
        }

        /* Scaled to comfortably cover even large / ultrawide
           screens now that the splash is truly full-viewport. */
        #landing-hex.zoom {
            backdrop-filter: none;
            box-shadow: none;
            border-color: transparent;
            background: linear-gradient(145deg, #60A5FA, #A855F7);
            transform: scale(45);
        }

        #landing-hex.zoom span {
            opacity: 0;
            transition: opacity .3s ease;
        }

        #landing-hex span {
            font-size: 44px;
            font-weight: 800;
            letter-spacing: 2px;
            color: white;
            text-shadow: 0 0 14px rgba(255,255,255,.65);
        }

        .landing-brand {
            margin-top: 26px;
            font-size: 32px;
            font-weight: 800;
            letter-spacing: 3px;
            background: linear-gradient(90deg, #FFFFFF, #60A5FA, #A855F7);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            -webkit-text-fill-color: transparent;
        }

        .landing-hint {
            margin-top: 10px;
            color: #94A3B8;
            font-size: 14px;
            letter-spacing: .5px;
        }

        @keyframes floaty {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-8px); }
        }

    </style>

    <script>
        function enterApp() {
            var hex = document.getElementById('landing-hex');
            var wrap = document.getElementById('landing-wrap');

            // Force layout so the browser registers the starting
            // state before we toggle the class, guaranteeing the
            // transition always plays smoothly from scale(1)
            // rather than skipping straight to the end state.
            hex.getBoundingClientRect();

            requestAnimationFrame(function () {
                hex.classList.add('zoom');

                // Let the hexagon zoom mostly finish covering the
                // screen before the surrounding text starts fading,
                // so the two effects read as one continuous motion
                // instead of everything happening at once.
                setTimeout(function () {
                    wrap.classList.add('fade');
                }, 340);
            });

            setTimeout(function () {
                try {
                    window.top.location.href = '?entered=true';
                } catch (e) {
                    window.location.href = '?entered=true';
                }
            }, 1100);
        }
    </script>
    """

    st.iframe(html, height=1000)
