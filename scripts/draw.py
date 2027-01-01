"""Draws the fixed artwork: cover, project panels, skills, merge strip and buttons.

Change a word or a colour here, run `python3 scripts/draw.py`, and commit the new art.
"""
import math

from comic import *


def box_head():
    """The character: a taped cardboard box with a face."""
    body = ""
    body += f'<path d="M592 218l26-30h132l-20 30Z" fill="#7fdcff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    body += f'<path d="M730 218l20-30v112l-20 42Z" fill="#0079b0" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    body += f'<rect x="592" y="218" width="138" height="124" fill="{CYAN}" stroke="{INK}" stroke-width="4"/>'
    body += f'<path d="M650 218l18-30h22l-16 30v26l-6-5-6 5-6-5-6 5Z" fill="{PAPER}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
    for ex in (612, 676):
        body += (f'<g class="lid c"><rect x="{ex}" y="258" width="36" height="34" fill="{INK}"/>'
                 f'<g class="look"><rect x="{ex + 13}" y="263" width="16" height="16" fill="{WHITE}"/></g></g>')
    body += f'<path d="M634 314q26 14 54-2" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    return body


def cover():
    W, H = 840, 440
    lines = ["I am here to build and chill.", "I turn messy data into clean APIs.", "I build AI tools in Python."]
    css = """
.spin{transform-origin:668px 250px;animation:spin 70s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.l{animation:hop 6s cubic-bezier(.3,0,.3,1) infinite}
@keyframes hop{0%,9%,100%{transform:none}3%{transform:translateY(-20px) rotate(-5deg)}6%{transform:translateY(4px) scaleY(.95)}}
.head{transform-origin:668px 330px;animation:nod 3.2s ease-in-out infinite}
@keyframes nod{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg) translateY(-4px)}}
.lid{animation:blink 4.6s infinite}
@keyframes blink{0%,91%,97%,100%{transform:none}94%{transform:scaleY(.08)}}
.look{animation:look 9s infinite}
@keyframes look{0%,40%,100%{transform:none}45%,70%{transform:translate(-7px,2px)}75%,95%{transform:translate(0,5px)}}
.h1{animation:type .34s ease-in-out infinite alternate}.h2{animation:type .34s -.34s ease-in-out infinite alternate}
@keyframes type{to{transform:translateY(-7px)}}
.say{opacity:0;animation:say 13.5s infinite}
.say0{opacity:1}
@keyframes say{0%,33.2%{opacity:1}33.3%,100%{opacity:0}}
"""
    body = f'<g class="spin">{rays(668, 250, 900, 18, "#ffcb00")}</g>'
    body += halftone(420, 120, 850, 450, 15, MAGENTA, lambda x, y: 1.02 - math.hypot(x - 850, y - 450) / 330)

    # the name, one letter at a time so each can jump
    body += '<g transform="rotate(-3 40 200)">'
    size, i = 133, 0
    for word, x, y in (("PRATHAMESH", 36, 176), ("KANASE", 96, 290)):
        back, front = "", ""
        for ch in word:
            o = f'stroke="{INK}" stroke-width="9" stroke-linejoin="round"'
            letter = (text(ch, x + 10, y + 10, size, "bangers", INK, extra=o)
                      + text(ch, x + 6, y + 6, size, "bangers", CYAN, extra=o + ' paint-order="stroke"')
                      + text(ch, x, y, size, "bangers", WHITE, extra=o + ' paint-order="stroke"'))
            front += f'<g class="l c" style="animation-delay:{1 + i * 0.09:.2f}s">{letter}</g>'
            x += width(ch, size) + 3
            i += 1
        body += back + front
    body += "</g>"

    # the box-head at his laptop
    body += f'<path d="M560 445C566 372 606 344 668 344S770 372 776 445Z" fill="{INK}"/>'
    body += f'<path d="M640 346l-6 44M696 346l6 44" stroke="{MAGENTA}" stroke-width="5" stroke-linecap="round"/>'
    body += f'<g class="head">{box_head()}</g>'
    body += f'<g class="h1"><circle cx="584" cy="412" r="19" fill="{PAPER}" stroke="{INK}" stroke-width="4"/></g>'
    body += f'<g class="h2"><circle cx="752" cy="412" r="19" fill="{PAPER}" stroke="{INK}" stroke-width="4"/></g>'
    body += f'<path d="M596 372h144l10 72H586Z" fill="{WHITE}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    body += text("</>", 668, 420, 36, "bangers", MAGENTA, "middle", 2)

    # speech bubble, typed out line by line
    bx, by, bw, bh = 34, 336, 486, 74
    body += (f'<path d="M{bx + 28} {by}H{bx + bw - 28}a28 28 0 0 1 26 18L584 346 {bx + bw} {by + 44}'
             f'a28 30 0 0 1-28 30H{bx + 28}a28 28 0 0 1-28-28v-18a28 28 0 0 1 28-28Z" fill="{WHITE}" '
             f'stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    # each line hides behind a white cover that slides away; the clip keeps it inside the bubble
    body += (f'<clipPath id="bub"><rect x="{bx + 20}" y="{by + 8}" width="{bw - 40}" height="{bh - 16}"/></clipPath>'
             '<g clip-path="url(#bub)">')
    for n, s in enumerate(lines):
        w = width(s, 28, "comic")
        css += (f".t{n}{{transform:translateX({w + 8:.0f}px);animation:t{n} 13.5s {n * 4.5}s infinite}}"
                f"@keyframes t{n}{{0%{{transform:none;animation-timing-function:steps({len(s)})}}"
                f"13%,100%{{transform:translateX({w + 8:.0f}px)}}}}")
        body += (f'<g class="say say{n}" style="animation-delay:{n * 4.5}s">' + text(s, bx + 26, by + 46, 28)
                 + f'<g class="t{n}"><rect x="{bx + 24}" y="{by + 14}" width="{w + 4:.0f}" height="46" fill="{WHITE}" '
                 f'/><rect x="{bx + 26}" y="{by + 20}" width="4" height="34" fill="{MAGENTA}"/></g></g>')
    body += "</g>"
    return page(W, H, "Prathamesh Kanase", css, body, YELLOW)


def avatar():
    """Profile picture. Kept inside a circle, because GitHub crops it to one."""
    body = f'<rect x="530" y="130" width="280" height="280" fill="{YELLOW}"/>' + rays(668, 262, 260, 16, "#ffcb00")
    body += halftone(530, 250, 810, 410, 11, MAGENTA, lambda x, y: (y - 268) / 105)
    body += f'<path d="M548 420C556 366 604 342 668 342S780 366 788 420Z" fill="{INK}"/>'
    body += f'<path d="M640 344l-5 46M696 344l5 46" stroke="{MAGENTA}" stroke-width="6" stroke-linecap="round"/>'
    save("avatar.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="538 136 264 264" width="1000" height="1000" role="img">'
         f"<title>A character with a blue cardboard box for a head</title>{body}{box_head()}</svg>\n")


def panel(name, title, kind, words, tint, art, css):
    W, H, cut = 400, 336, 180
    body = f'<rect width="{W}" height="{cut}" fill="{tint}"/><clipPath id="top"><rect width="{W}" height="{cut}"/></clipPath><g clip-path="url(#top)">' + art + "</g>"
    body += f'<path d="M0 {cut}H{W}" stroke="{INK}" stroke-width="4"/>'
    body += caption(kind, 20, cut - 16, 17)
    body += text(title, 20, cut + 62, 40, "bangers", track=1)
    for i, line in enumerate(words):
        body += text(line, 20, cut + 90 + i * 23, 19)
    save(name, page(W, H, title, css, body, WHITE))


def datasetu():
    """Scattered spreadsheet cells snap into a tidy grid, then become JSON."""
    css = """.b{animation:pop 7s infinite}
@keyframes pop{0%,34%{transform:scale(0)}40%{transform:scale(1.35)}44%,88%{transform:none}93%,100%{transform:scale(0)}}
.scan{opacity:0;animation:scan 7s infinite}
@keyframes scan{0%,10%{opacity:1;transform:translateX(-170px)}34%{opacity:1;transform:translateX(170px)}35%,100%{opacity:0;transform:translateX(170px)}}"""
    jumble = [(-52, -18, -28), (20, -34, 16), (-10, 26, 42), (48, -22, -14), (-58, 24, 22), (34, 30, -36),
              (-22, -30, 12), (60, 10, 30), (-40, 34, -18), (14, 22, 50), (-26, -14, -44), (52, 30, 20)]
    fills = [YELLOW, WHITE, MAGENTA, CYAN]
    art = halftone(0, 0, 400, 180, 13, CYAN, lambda x, y: 0.62 - y / 230, 0.55)
    for i, (dx, dy, r) in enumerate(jumble):
        c, row = i % 4, i // 4
        css += (f".j{i}{{animation:j{i} 7s cubic-bezier(.3,1.5,.5,1) infinite}}@keyframes j{i}{{0%,{13 + c * 5}%,97%,100%"
                f"{{transform:translate({dx}px,{dy}px) rotate({r}deg)}}{20 + c * 5}%,90%{{transform:none}}}}")
        art += f'<g class="j{i} c">' + box(112 + c * 45, 34 + row * 36, 41, 32, fills[0] if row == 0 else WHITE)
        art += f'<rect x="{120 + c * 45}" y="{47 + row * 36}" width="{25 if (i * 7) % 3 else 16}" height="6" fill="{INK if row == 0 else fills[1:][(i + row) % 3] if fills[1:][(i + row) % 3] != WHITE else INK}"/></g>'
    art += f'<g class="scan"><rect x="196" y="18" width="8" height="140" fill="{MAGENTA}" stroke="{INK}" stroke-width="2"/></g>'
    art += f'<g class="b c">{shout("{", 52, 128, 120, MAGENTA, depth=4)}</g><g class="b c">{shout("}", 306, 128, 120, MAGENTA, depth=4)}</g>'
    panel("datasetu.svg", "DataSetu", "Solo build",
          ["Turns messy Indian government", "spreadsheets into clean REST APIs", "with a single command."], "#d8f2fc", art, css)


def sikora():
    """The answer gate: a wrong sum shakes the lock, the right one opens it."""
    css = """.w{opacity:0;animation:w 8s infinite}@keyframes w{0%,9%{opacity:0}10%,42%{opacity:1}43%,100%{opacity:0}}
.r{animation:r 8s infinite}@keyframes r{0%,54%{opacity:0;transform:scale(.3)}57%{opacity:1;transform:scale(1.3)}60%,96%{opacity:1;transform:none}100%{opacity:0;transform:none}}
.lock{animation:shake 8s infinite}@keyframes shake{0%,18%,30%,100%{transform:none}20%,24%,28%{transform:translateX(-7px)}22%,26%{transform:translateX(7px)}}
.bar{transform-origin:336px 76px;transform:translateY(-7px) rotate(24deg);animation:open 8s infinite}
@keyframes open{0%,58%{transform:none}62%,96%{transform:translateY(-7px) rotate(24deg)}100%{transform:none}}
.ask{opacity:0;animation:ask 8s infinite}@keyframes ask{0%,28%{opacity:0;transform:scale(.4)}32%,50%{opacity:1;transform:none}53%,100%{opacity:0;transform:none}}
.ray{opacity:.9;animation:ray 8s infinite}@keyframes ray{0%,58%{opacity:0}62%,96%{opacity:.9}100%{opacity:0}}"""
    art = halftone(0, 0, 400, 180, 13, MAGENTA, lambda x, y: 0.62 - y / 230, 0.45)
    art += f'<g class="ray">{rays(308, 96, 220, 12, YELLOW)}</g>'
    art += box(18, 58, 224, 78, WHITE, 4)
    art += text("1/2 + 1/3 =", 32, 110, 30, "bangers", track=1)
    art += '<g class="w">' + text("2/5", 186, 110, 30, "bangers", MAGENTA, track=1) + f'<path d="M182 114l46-34" stroke="{INK}" stroke-width="5" stroke-linecap="round"/></g>'
    art += '<g class="r c">' + text("5/6", 186, 110, 30, "bangers", "#0079b0", track=1) + "</g>"
    art += f'<g class="ask c"><path d="M40 12H222a12 12 0 0 1 12 12v8a12 12 0 0 1-12 12H92L74 62 72 44H40a12 12 0 0 1-12-12v-8a12 12 0 0 1 12-12Z" fill="{YELLOW}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>' + text("Same size pieces?", 131, 35, 19, anchor="middle") + "</g>"
    art += f'<g transform="translate(0 13)"><g class="lock"><g class="bar"><path d="M280 88V66a28 28 0 0 1 56 0V88" fill="none" stroke="{INK}" stroke-width="20"/><path d="M280 88V66a28 28 0 0 1 56 0V88" fill="none" stroke="{WHITE}" stroke-width="11"/></g>'
    art += box(262, 82, 92, 70, CYAN, 4, 8) + f'<circle cx="308" cy="110" r="9" fill="{INK}"/><path d="M304 112h8l4 22h-16Z" fill="{INK}"/></g></g>'
    panel("sikora.svg", "Sikora AI", "Team build",
          ["A tutor that finds out why you are", "stuck. I built the gate that opens only", "when you get the answer right."], "#fde0f0", art, css)


def wards():
    """A hospital record with its private details being inked out."""
    css = """.k{animation:k 7s infinite backwards}@keyframes k{0%,8%{transform:scaleX(0)}18%,90%{transform:none}96%,100%{transform:scaleX(0)}}
.k{transform-box:fill-box;transform-origin:left}
.s{animation:s 7s infinite}@keyframes s{0%,44%{opacity:0;transform:scale(2.4) rotate(-30deg)}49%{opacity:1;transform:scale(.9) rotate(0)}52%,92%{opacity:1;transform:none}97%,100%{opacity:0;transform:none}}"""
    art = halftone(0, 0, 400, 180, 13, "#ffc400", lambda x, y: 0.72 - y / 230, 0.9)
    art += f'<g transform="rotate(-3 180 100)"><path d="M58 16H330V210H58Z" fill="{WHITE}" stroke="{INK}" stroke-width="4"/>'
    art += f'<rect x="58" y="16" width="272" height="26" fill="{CYAN}" stroke="{INK}" stroke-width="4"/>' + text("Patient record", 70, 35, 17)
    rows = [("Name", "Asha Example", "[NAME]"), ("Phone", "00000 00000", "[PHONE]"), ("Fever", "3 days", None)]
    for i, (k, v, mask) in enumerate(rows):
        y = 70 + i * 32
        art += text(k, 72, y, 20, fill="#555") + text(v, 142, y, 20)
        if mask:
            art += (f'<g class="k" style="animation-delay:{i * 0.9}s"><rect x="138" y="{y - 20}" width="150" height="27" fill="{INK}"/>'
                    + text(mask, 148, y, 18, fill=YELLOW) + "</g>")
    art += "</g>"
    art += f'<g class="s c"><g transform="rotate(10 318 118)">{burst(318, 112, 52, MAGENTA, 12, .78)}' + text("SAFE!", 318, 123, 32, "bangers", WHITE, "middle", 1) + "</g></g>"
    panel("secret-wards.svg", "Secret Wards", "Team build",
          ["Hides personal details in hospital", "records, in English, Hindi and", "Hinglish. Fully offline, no LLMs."], "#fffbc2", art, css)


def ev():
    """A car on charge: current runs down the cable and the battery fills."""
    css = """.f{animation:f 5s infinite}@keyframes f{0%{opacity:0}6%,94%{opacity:1}100%{opacity:0}}
.flow{stroke-dasharray:10 14;animation:flow .7s linear infinite}@keyframes flow{to{stroke-dashoffset:-24}}
.z{animation:z .9s ease-in-out infinite alternate}@keyframes z{to{transform:scale(1.2) rotate(8deg)}}
.car{animation:car .45s ease-in-out infinite alternate}@keyframes car{to{transform:translateY(-1.5px)}}"""
    art = halftone(0, 0, 400, 180, 13, CYAN, lambda x, y: 0.6 - y / 230, 0.45)
    art += f'<rect y="146" width="400" height="40" fill="{INK}"/><path d="M0 166H400" stroke="{YELLOW}" stroke-width="4" stroke-dasharray="26 18"/>'
    art += box(30, 40, 62, 106, MAGENTA, 4, 6) + box(40, 52, 42, 30, WHITE, 3)
    art += f'<g class="z c"><path d="M64 54l-13 16h9l-4 12 14-17h-9Z" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/></g>'
    cable = "M92 104C122 104 112 138 138 132S150 112 166 112"
    art += f'<path d="{cable}" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path class="flow" d="{cable}" fill="none" stroke="{YELLOW}" stroke-width="5"/>'
    art += '<g class="car">'
    art += f'<path d="M166 138V112q0-12 14-14l26-4 24-30q6-8 16-8h58q10 0 17 8l22 28 20 6q13 4 13 18v22Z" fill="{CYAN}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    art += f'<path d="M220 94l18-23q3-4 9-4h20v27ZM276 67h27q5 0 9 5l17 22h-53Z" fill="{WHITE}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
    art += box(222, 104, 104, 24, WHITE, 3)
    for i in range(5):
        art += f'<rect class="f" style="animation-delay:{i * 0.55 - 5}s" x="{227 + i * 19.4:.1f}" y="109" width="16" height="14" fill="{MAGENTA if i < 1 else YELLOW}" stroke="{INK}" stroke-width="1.5"/>'
    art += "</g>"
    for cx in (212, 334):
        art += f'<circle cx="{cx}" cy="140" r="19" fill="{INK}"/><circle cx="{cx}" cy="140" r="8" fill="{WHITE}"/>'
    panel("ev-charging.svg", "EV Charging Network", "Solo pitch",
          ["City hubs with valet pickup, plus", "shared chargers along the highway,", "as an interactive slide deck."], "#e6f7e9", art, css)


def merged():
    """A branch joining main: the two pull requests merged into Ant Design."""
    W, H = 840, 236
    path = "M428 190C500 190 486 74 560 74S604 74 640 74"
    css = """.dot{offset-path:path('%s');animation:go 5s cubic-bezier(.5,0,.3,1) infinite;offset-distance:100%%}
@keyframes go{0%%{offset-distance:0}34%%,100%%{offset-distance:100%%}}
.hit{animation:hit 5s infinite}@keyframes hit{0%%,31%%{transform:scale(0) rotate(-40deg)}37%%{transform:scale(1.25) rotate(6deg)}42%%,94%%{transform:none}100%%{transform:scale(0)}}
.ln{stroke-dasharray:5 15;stroke-linecap:round;animation:ln 1.1s linear infinite}@keyframes ln{to{stroke-dashoffset:-20}}""" % path
    body = halftone(400, 5, 840, 236, 14, "#33c3f7", lambda x, y: (x - 430) / 430)
    body += f'<path d="M440 74H840" stroke="{INK}" stroke-width="16"/><path class="ln" d="M440 74H840" stroke="{YELLOW}" stroke-width="5"/>'
    body += f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="16"/><path d="{path}" fill="none" stroke="{MAGENTA}" stroke-width="8"/>'
    for x in (466, 530):
        body += f'<circle cx="{x}" cy="74" r="13" fill="{WHITE}" stroke="{INK}" stroke-width="5"/>'
    body += f'<circle cx="428" cy="190" r="13" fill="{WHITE}" stroke="{INK}" stroke-width="5"/>'
    body += f'<circle class="dot" r="15" fill="{YELLOW}" stroke="{INK}" stroke-width="5"/>'
    body += f'<g class="hit c"><g transform="rotate(-7 700 118)">{burst(700, 118, 108, MAGENTA, 15, .8, 4, .72)}'
    body += shout("MERGED!", 700, 135, 50, YELLOW, anchor="middle", depth=3, stroke=3) + "</g></g>"
    body += text("2 pull requests merged into", 32, 62, 27)
    body += shout("Ant Design", 30, 136, 74, WHITE, depth=5, stroke=4)
    body += text("One adds tests for Splitter, one", 32, 178, 21) + text("improves the docs for contributors.", 32, 204, 21)
    save("merged.svg", page(W, H, "Two pull requests merged into Ant Design", css, body, CYAN))


def skills():
    W, H = 840, 210
    css = """.p{animation:p 4.8s infinite}@keyframes p{0%,18%,100%{transform:none}5%{transform:scale(1.22) rotate(-7deg)}10%{transform:scale(.96) rotate(3deg)}}
.sp{transform-origin:420px 105px;animation:sp 90s linear infinite}@keyframes sp{to{transform:rotate(-360deg)}}"""
    body = f'<g class="sp">{rays(420, 105, 480, 22, "#ff3fae")}</g>'
    items = [("Python!", 128, YELLOW, MAGENTA, 104, 50), ("Java!", 332, CYAN, WHITE, 88, 52),
             ("HTML!", 514, WHITE, CYAN, 88, 50), ("CSS!", 704, YELLOW, WHITE, 96, 62)]
    for i, (s, x, f, t, r, size) in enumerate(items):
        y = 105 + (8 if i % 2 else -4)
        body += (f'<g class="p c" style="animation-delay:{i * 0.6}s"><g transform="rotate({(-6, 5, -4, 6)[i]} {x} {y})">'
                 f'{burst(x, y, r, f, 14, .78, 4, .86)}{shout(s, x, y + size * .36, size, t, depth=4, stroke=3, anchor="middle")}</g></g>')
    save("skills.svg", page(W, H, "Skills: Python, Java, HTML and CSS", css, body, MAGENTA))


def button(name, label, fill):
    w = round(width(label, 26, "bangers", 1)) + 52
    save(name, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 56" width="{w}" height="56" role="img"><title>{label}</title>'
         f'<rect width="{w}" height="56" rx="9" fill="{WHITE}"/><rect x="7" y="8" width="{w - 10}" height="45" rx="7" fill="{INK}"/>'
         + box(4, 4, w - 11, 44, fill, 3, 7) + text(label, (w - 7) / 2, 36, 26, "bangers", INK, "middle", 1) + "</svg>\n")


if __name__ == "__main__":
    save("cover.svg", cover())
    avatar(); merged(); datasetu(); sikora(); wards(); ev(); skills()
    button("button-portfolio.svg", "Read my portfolio", YELLOW)
    button("button-linkedin.svg", "LinkedIn", CYAN)
