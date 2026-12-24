"""Run python3 heads.py. Each drawing lives in a local 300-unit coordinate system.
M, L, Q, C and Z are absolute SVG commands. Pressure is full pen width along
the stroke, in the same units as the points. L and R refer to the page front.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import re

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

OUT = Path(__file__).resolve().parent
INK, WHITE = 20, 255
GUIDES = (149, 202, 232, 300)  # eye, nose base, mouth, chin after spacing pass
CELL = (450, 520)
ORIGIN = (225, 86)
VIEWS = ('front', 'three_quarter', 'profile')
LABELS = ('FRONT', 'THREE-QUARTER', 'PROFILE')


@dataclass
class Mark:
    name: str
    path: str
    pressure: tuple = ()  # empty means closed shape
    color: int = INK
    frame: tuple = (0, 0, 1, 1)  # x, y, scale x, scale y


class Drawing(dict):
    def add(self, name, d, widths=(), color=INK, frame=(0, 0, 1, 1)):
        assert name not in self
        self[name] = Mark(name, d, widths, color, frame)

    def lights(self, part, *paths, frame=(0, 0, 1, 1)):
        for i, path in enumerate(paths):
            self.add(f'{part}_light_{i}', path, (.05, 1.55, .08), WHITE, frame)


def neck(p, woman, view):
    # Two tendons, long tapering exits. Keep the shoulders out of the face.
    shapes = {
        (False, 0): ('M-79 226 Q-76 318 -80 333 Q-85 352 -169 381',
                     'M80 226 Q77 309 81 331 Q86 348 167 382',
                     'M-58 282 Q-38 323 -22 365', 'M61 288 Q49 326 29 360'),
        (False, 1): ('M-79 182 C-72 227 -79 304 -90 329 Q-100 351 -176 375',
                     'M59 271 Q55 322 65 347 Q75 359 131 380',
                     'M-58 251 Q-32 319 1 363', 'M48 310 L33 358'),
        (False, 2): ('M-81 187 Q-75 272 -105 323 Q-121 345 -173 370',
                     'M59 276 C39 309 34 341 39 359 L73 380',
                     'M-44 223 Q-29 292 2 353', 'M34 305 L23 336'),
        (True, 0): ('M-55 241 Q-49 318 -57 338 Q-66 355 -162 378',
                    'M54 241 Q49 322 57 338 Q66 354 165 379',
                    'M-39 302 L-14 361', 'M40 300 Q28 341 18 359'),
        (True, 1): ('M-80 194 C-60 241 -66 306 -73 331 Q-77 350 -163 375',
                    'M46 274 Q40 327 53 348 Q66 362 124 379',
                    'M-50 264 Q-27 327 2 362', 'M39 320 L28 355'),
        (True, 2): ('M-74 208 Q-63 262 -88 321 Q-97 343 -166 372',
                    'M54 278 C28 302 22 335 30 356 L65 379',
                    'M-35 229 Q-23 295 3 348', 'M28 301 L18 337')
    }
    for i, d in enumerate(shapes[woman, view]):
        p.add(('neck_L','neck_R','tendon_L','tendon_R')[i], d,
              (2, 2.6, 2.1, 1.8, .04) if i < 2 else (.06, 1.28, .08))


def ear(p, side, frame, woman=False, narrow=False):
    def put(part, path, w=()):
        p.add(part+'_'+side, path, w, frame=frame)
    # Root is the upper attachment. The near ear opens out as the head turns.
    if narrow:
        put('ear', 'M0 0 C-10 -23 -26 -17 -22 13 C-21 29 -11 40 -6 51 Q-2 59 5 56', (2,2.5,2,2.6,1.8))
        put('helix', 'M-17 16 Q-17 -19 -6 6 L-2 19 Q-10 26 -3 36', (.1,1.6,2,1.4,.1))
        put('concha', 'M-9 5 Q-17 19 -7 30 Q-4 33 -3 36', (.1,1.2,2.6,.1))
    else:
        put('ear', 'M1 1 C-10 -19 -30 -26 -37 -8 C-45 12 -31 31 -21 42 Q-6 61 5 50', (1.4,2.65,2.2,2.95,1.5))
        put('helix', 'M-32 12 C-35 -15 -19 -10 -12 2 Q-5 12 -6 17', (.08,1.6,2.1,.15))
        put('concha', 'M-11 5 Q-23 16 -13 26 L-7 32 Q-18 31 -21 24', (.18,2.35,2.8,1.3,.05))
    if woman:
        x,y,s,t = frame
        hoop = (x-(3 if narrow else 6)*s, y+(53 if narrow else 49)*t, .78 if narrow else .98, 1)
        p.add('hoop_'+side, 'M-3 -2 C-18 0 -14 25 0 24 C13 23 14 2 4 1', (1.2,2.35,2.6,2,1), frame=hoop)
        p.add('hoop_return_'+side, 'M-7 3 C-11 17 2 26 6 13 Q8 7 4 2', (.1,1.25,1.8,.2), frame=hoop)


def eye(p, side, x, y, sx, sy, woman=False, gaze=0):
    """Local x runs from the inside corner towards the temple on either side."""
    frame = (x,y,sx,sy)
    def put(part,d,w=(),color=INK):
        p.add(part+'_'+side,d,w,color,frame)
    iris = (x+gaze, y, abs(sx)**.48,sy)
    if woman:
        put('upper_lid', 'M-23 6 Q-15 -11 4 -11 Q19 -10 30 -16 L25 -9 L32 -10 Q27 -5 21 -3 Q19 1 16 3 Q18 -4 6 -6 C-6 -9 -15 -4 -23 6Z')
        put('lash','M13 -9 Q19 -10 22 -16', (2.3,1.55,.05))
        put('lower_lid','M-18 6 Q-8 10 4 9 Q17 8 21 -3', (.06,1.4,1.6,2))
        put('crease','M-22 -1 Q-14 -17 10 -15', (.1,1.3,.1))
        put('brow','M-26 -21 Q-25 -26 -21 -27 L6 -34 Q20 -37 32 -23 Q19 -31 10 -29 L-20 -19 Q-25 -18 -26 -21Z')
        disc = 'M-10 -7 C-13 12 11 16 10 -7 Q0 -10 -10 -7Z'
    else:
        put('upper_lid', 'M-23 4 Q-15 -9 4 -9 Q15 -9 26 2 Q14 -5 5 -5 Q-11 -6 -23 4Z')
        put('lower_lid', 'M-17 5 Q6 13 21 0', (.05,1.45,1.25,.1))
        put('crease', 'M-24 0 Q-18 -14 6 -12 Q17 -12 23 -5', (.1,1.45,1,.12))
        put('brow', 'M-30 -13 Q-30 -22 -22 -24 L9 -32 Q23 -34 36 -13 Q24 -23 13 -21 Q-7 -19 -23 -13 Q-28 -11 -30 -13Z')
        put('brow_tip','M-33 -12 L-29 -22', (.1,1.5,.1))
        disc = 'M-9 -5 C-10 11 10 12 9 -6 Q-1 -8 -9 -5Z'
    p.add('iris_'+side, disc, frame=iris)
    p.add('spark_'+side, 'M-5 -3 Q-4 -6 -1 -4 Q1 -1 -2 0 Q-6 1 -5 -3Z', (), WHITE, iris)


def profile_eye(p, x, woman=False):
    frame=(x,142,1,1)
    def put(part,d,w=(),color=INK):
        p.add(part+'_L',d,w,color,frame)
    if woman:
        put('brow','M-35 -20 Q-9 -44 8 -27 L12 -18 Q-5 -31 -35 -20Z')
        put('upper_lid','M-27 -14 Q-19 -8 -8 -11 Q8 -13 11 -4 Q-1 -9 -14 -1 Q-26 -5 -27 -14Z')
        put('lash','M-13 -8 Q-19 -10 -20 -16', (2.6,1.6,.04))
    else:
        put('brow','M-37 -14 Q-8 -39 8 -26 Q14 -21 14 -14 Q-5 -26 -37 -14Z')
        put('upper_lid','M-19 0 Q-2 -14 11 -6 L12 -3 Q0 -7 -19 0Z')
    put('crease','M-16 -8 Q-1 -18 8 -11', (.1,1.25,.1))
    put('lower_lid','M-15 -1 Q-6 6 9 9', (1.6,1.4,.08))
    put('iris','M1 -6 Q-3 3 6 7 Q11 3 8 -6Z')
    put('spark','M5 -4 Q8 -4 7 -1 Q4 1 4 -2Z', (), WHITE)


def man_front(p):
    ear(p,'L',(-90,154,1,1),narrow=True)
    ear(p,'R',(90,153,-1,1),narrow=True)
    p.add('jaw','M-92 128 Q-88 214 -81 240 Q-78 256 -36 286 Q-23 300 -3 300 Q22 301 36 291 Q77 262 81 242 Q89 195 92 122', (2,2.6,3,2.1,2.5,2.7,1))
    p.add('hair_mass','''M-90 167 L-95 145 Q-108 133 -106 115 Q-112 107 -107 92 Q-111 82 -103 69
        Q-103 54 -91 47 Q-91 37 -77 32 Q-73 20 -61 20 Q-56 11 -43 12
        Q-33 3 -25 7 Q-14 -2 -4 2 Q11 -3 19 4 Q27 0 39 9 Q57 9 62 17
        Q75 18 79 30 Q92 33 94 47 Q103 53 103 67 Q111 79 106 90 Q112 103 106 117
        Q107 135 96 143 L90 165 L85 134 L79 116 L80 92 L73 71 Q68 57 52 56
        L54 53 Q39 56 30 52 Q22 56 16 52 L0 55 L4 52 Q-15 55 -28 52 Q-38 56 -45 53
        Q-69 55 -75 69 L-80 93 L-79 113 L-86 127Z''')
    p.lights('curl','M-84 58 Q-85 41 -69 41 Q-65 32 -56 36','M-72 48 Q-64 39 -59 44',
             'M-39 25 Q-30 14 -20 19 Q-14 13 -6 17','M64 43 Q76 42 77 54','M90 85 Q97 89 93 98')
    p.add('beard_mass','''M-90 135 Q-87 165 -79 182 L-78 176 Q-76 194 -63 211 L-64 205 L-55 220
        Q-47 206 -25 204 Q-1 197 1 205 Q4 198 24 204 Q48 207 55 220
        L66 203 L65 209 Q77 192 78 177 L80 183 L90 141 Q90 205 82 241
        Q79 257 38 291 Q23 303 -2 300 Q-22 301 -36 289 Q-79 257 -82 241 Q-90 208 -90 135Z''')
    p.add('muzzle','''M-44 226 Q-40 216 -21 217 L-4 214 L0 211 L4 215 Q36 216 43 225
        Q47 244 35 256 L35 251 L25 259 L22 253 L13 246 L20 241 Q-1 244 -20 241
        L-13 246 L-22 255 L-26 259 L-28 255 L-36 257 Q-46 246 -44 226Z''', (),WHITE)
    p.lights('beard','M-77 211 Q-73 231 -63 239','M-72 231 L-67 241','M64 248 L72 229',
             'M-22 273 Q-21 283 -15 288','M8 291 Q16 283 15 271','M-6 205 L-14 213')
    eye(p,'L',-44,142,-1,1)
    eye(p,'R',44,142,1,1)
    p.add('bridge','M11 147 Q10 161 22 179 Q27 188 17 192',(.06,1.4,2.15,1.1))
    p.add('wing','M-19 179 Q-27 190 -15 192',(.1,1.7,.4))
    p.add('nostril_L','M-17 190 Q-15 184 -4 193 Q-13 191 -17 190Z')
    p.add('nostril_R','M4 193 Q14 184 18 190 Q12 190 4 193Z')
    p.add('nose_base','M-9 194 Q1 199 8 194',(.1,1.7,.1))
    p.add('mouth','M-39 225 Q-34 228 -17 227 Q-6 226 1 228 Q7 226 17 227 Q33 228 39 225',(.35,2.9,1.3,1.8,1.25,2.5,.3))
    p.add('lower_lip','M-15 237 Q1 240 14 236',(.1,1.1,.06))


def man_turn(p):
    ear(p,'L',(-57,155,1.03,1))
    p.add('jaw','M-58 195 L-45 244 Q-40 265 30 294 Q50 303 75 297 Q89 293 92 267 L98 222 Q111 181 104 166 L101 151 Q108 127 99 110 L87 67', (2,2.6,2,2.8,2.1,2.45,2,2.9,1.7))
    p.add('hair_mass','''M-81 201 Q-101 189 -104 166 Q-114 155 -111 134 Q-119 126 -115 110
        Q-120 98 -113 82 Q-116 71 -106 61 Q-107 48 -93 40 Q-90 29 -78 27
        Q-72 17 -61 17 Q-52 8 -41 10 Q-32 1 -16 5 Q-3 -3 10 2 Q24 -2 32 5
        Q46 4 54 13 Q66 13 73 26 Q86 28 88 42 Q100 52 97 65 Q104 79 99 111
        L89 76 Q85 58 73 56 L76 54 Q60 57 53 53 Q44 56 35 53 L39 55
        Q24 52 8 57 L10 54 Q-5 56 -14 62 L-26 85 L-24 92 Q-43 113 -45 130 L-54 149 L-55 169
        C-66 138 -85 124 -95 147 Q-104 165 -81 201Z''')
    p.lights('curl','M-90 68 Q-94 55 -81 52 Q-80 42 -69 44','M-80 63 Q-80 52 -71 53',
             'M-49 28 Q-41 19 -33 23 Q-26 14 -15 19','M-10 15 Q1 9 8 15','M64 35 Q75 34 77 44','M-96 99 Q-90 84 -82 92')
    p.add('beard_mass','''M-57 136 L-48 158 L-48 152 Q-42 171 -29 180 L-29 175 Q-23 188 0 203 L-4 196 L17 217
        Q26 203 61 201 L64 205 Q70 199 83 204 L98 214 L101 200 Q99 239 93 268
        Q90 295 75 298 Q53 303 30 295 Q-41 266 -46 244 L-57 196Z''')
    p.add('muzzle','''M24 226 Q27 217 54 216 L64 212 L70 215 Q89 217 89 227 L86 243
        L79 255 L76 250 L72 254 L67 246 L74 241 Q64 244 45 240 L52 246
        L47 255 L42 253 L39 258 Q18 250 24 226Z''', (),WHITE)
    p.lights('beard','M-44 191 Q-43 208 -33 216','M-35 222 Q-34 232 -25 240',
             'M-29 222 L-20 235','M21 267 Q24 279 31 283','M68 270 Q68 283 62 290','M60 204 L50 212')
    eye(p,'L',13,142,-1,1,gaze=5)
    eye(p,'R',82,142,.63,.94,gaze=3)
    p.add('bridge','M61 137 Q59 153 79 177 Q86 186 74 189 L65 196',(.05,1.6,2.3,2.35,1.2))
    p.add('wing','M43 177 Q34 191 49 192',(.1,1.7,.2))
    p.add('nostril_L','M46 190 Q48 184 60 192 Q51 190 46 190Z')
    p.add('nose_base','M54 193 Q60 198 66 195',(.05,1.6,.25))
    p.add('mouth','M26 224 C30 229 48 225 60 228 Q67 226 74 227 Q81 228 87 226',(.1,2.9,1.6,1.4,2,1))
    p.add('lower_lip','M47 236 Q62 241 73 236',(.1,1.1,.1))


def man_side(p):
    ear(p,'L',(1,155,1.12,1))
    p.add('jaw','M0 201 L11 244 Q14 258 48 275 L71 291 Q86 301 104 299 Q118 297 112 274 L108 247', (2.4,2.7,2,2.8,3,2))
    p.add('face_edge','M85 64 Q94 91 102 109 Q107 118 99 134 Q95 143 103 150 L132 181 Q138 189 126 192 L115 197 L115 213', (1,2.6,2.9,2.1,2.45,3,2,2.6))
    p.add('hair_mass','''M-81 224 Q-89 208 -107 194 Q-119 188 -119 173 Q-129 167 -125 150
        Q-134 139 -131 125 Q-137 113 -131 98 Q-135 84 -126 74 Q-127 61 -114 52
        Q-111 39 -96 35 Q-92 23 -77 23 Q-69 12 -55 14 Q-48 5 -32 6 Q-19 -3 -7 3
        Q7 -3 21 5 Q34 3 45 12 Q60 13 67 24 Q80 27 82 40 Q93 47 91 77
        Q83 53 66 54 L69 51 Q53 52 43 58 L45 55 L28 65 L35 89 Q16 109 13 124 L3 167
        C-13 131 -38 122 -43 150 Q-47 173 -26 193 Q-40 202 -49 202 L-46 204 L-66 207Z''')
    p.lights('curl','M-109 79 Q-111 65 -96 62 Q-94 53 -84 55','M-98 72 Q-96 63 -88 66',
             'M-68 37 Q-59 25 -47 30 Q-45 22 -34 24','M18 22 Q30 17 39 27','M-116 131 Q-119 118 -111 115','M-20 80 Q-12 70 -6 74')
    p.add('beard_mass','''M0 143 L11 165 L10 158 Q17 175 36 188 L32 181 Q61 201 71 218
        Q76 207 103 201 Q119 196 120 216 L117 222 L111 220 L106 243 L114 274
        Q120 298 104 300 Q86 302 68 291 L46 275 Q12 258 10 244 L0 201Z''')
    p.add('muzzle','M79 224 Q89 215 112 217 L109 242 L96 241 L101 246 L96 254 L90 251 L89 255 Q77 244 79 224Z', (), WHITE)
    p.lights('beard','M12 198 Q15 216 24 223','M22 205 L29 216','M41 232 Q45 248 53 252',
             'M77 271 Q78 283 86 288','M106 205 L95 213')
    profile_eye(p,76)
    p.add('wing','M91 177 Q83 192 98 193',(.1,1.7,.2))
    p.add('nostril_L','M98 191 Q102 184 114 192 L104 191Z')
    p.add('lip_edge','M111 216 Q118 221 111 227 Q116 232 109 239 L108 248', (1.7,2.6,2.4,2))
    p.add('mouth','M81 224 Q93 228 112 227',(.7,2.5,1.35,2))


def bun(p, frame):
    p.add('bun','''M-67 24 Q-87 11 -78 -9 Q-80 -27 -61 -37 Q-55 -53 -33 -54 Q-17 -68 3 -62
        Q23 -67 39 -53 Q59 -51 68 -31 Q85 -21 81 0 Q88 16 62 32 Q3 4 -67 24Z''',frame=frame)
    p.lights('bun','M-67 10 Q-76 -31 -34 -48','M-55 -6 Q-48 -39 -17 -50',
             'M-15 0 C5 -14 43 -19 45 -44','M9 -4 Q44 -12 57 -32',
             'M49 10 Q71 -2 70 -19',frame=frame)
    p.add('bun_loop','M-63 -33 Q-99 -22 -75 11',(.1,1.6,.2),frame=frame)
    p.add('bun_loop_R','M57 -36 Q97 -33 76 5',(.1,1.3,.1),frame=frame)


def woman_front(p):
    bun(p,(0,0,1,1))
    ear(p,'L',(-83,154,.93,.9),True,True)
    ear(p,'R',(83,154,-.93,.9),True,True)
    p.add('jaw','''M-84 130 Q-86 175 -74 208 Q-68 239 -57 253 Q-41 273 -17 294 Q-11 300 0 300
        Q11 300 18 294 Q46 270 58 252 Q68 238 75 208 Q87 171 83 128''', (1.65,2.35,2.1,2.7,2,2.6,2.25,2.45,1.6))
    p.add('hair_mass','''M-83 164 C-94 140 -112 146 -110 108 Q-118 87 -105 66 Q-98 32 -73 22
        C-42 -9 36 -6 65 16 Q103 38 105 68 Q118 84 110 107 Q114 131 92 144 L83 165
        L80 127 Q79 100 58 81 L66 93 Q47 75 32 72 Q10 69 0 77 Q-17 65 -39 74 L-33 70
        Q-59 77 -70 101 L-65 88 Q-84 104 -81 134Z''')
    p.lights('sweep','M-93 68 C-83 24 -30 4 10 5','M-103 105 Q-100 76 -77 54',
             'M-92 111 Q-87 91 -66 77','M-26 28 Q-24 51 -6 67','M-7 33 Q-5 50 -1 62',
             'M15 63 Q48 49 45 24','M59 53 Q89 70 92 99','M73 76 Q99 96 99 115')
    p.add('wisp_L','M-62 81 C-83 115 -125 121 -116 94',(.3,1.9,1.35,.1))
    p.add('wisp_R','M92 123 C87 162 122 178 111 198',(.5,1.85,1.1,.1))
    p.add('temple_L','M-50 77 Q-75 85 -74 126 Q-74 140 -85 145',(.25,1.4,.9,.1))
    eye(p,'L',-43,142,-1,1,True)
    eye(p,'R',43,142,1,1,True)
    p.add('bridge','M7 163 Q7 170 14 180 Q19 189 12 191',(.08,1.4,1.85,.2))
    p.add('nostril_L','M-15 186 Q-14 191 -10 190 Q-6 189 -3 194',(.08,1.9,2,.2))
    p.add('nostril_R','M4 193 Q8 188 13 190',(.1,2.1,.1))
    p.add('nose_base','M-4 195 Q1 198 5 194',(.1,1.45,.15))
    p.add('mouth','M-31 224 Q-27 228 -12 227 L0 228 Q7 226 15 227 Q26 227 31 223', (1,2.8,1.2,1.75,1.15,2.6,1))
    p.add('lip_bow','M-22 225 Q-10 219 -6 221 L0 223 Q6 218 18 224',(.1,1.05,1.2,.95,.1))
    p.add('lower_lip','M-14 236 Q0 242 13 236',(.06,1.6,.06))


def woman_turn(p):
    bun(p,(-40,-1,1,.95))
    p.add('far_hoop','M89 214 C109 211 106 243 90 238 Q78 237 82 227',(1.4,2,2.5,1.4))
    p.add('far_hoop_return','M91 218 C104 224 94 243 84 230',(.1,1.45,.3))
    ear(p,'L',(-54,157,1,.92),True)
    p.add('jaw','''M-50 199 Q-41 231 -25 248 Q-4 270 38 295 Q47 301 58 299
        Q68 298 74 286 Q91 263 95 238 L99 216 Q112 187 104 166 Q99 153 102 142
        Q108 123 100 105 L86 68''',(1.8,2.55,2,2.7,2,2.2,2.6,1.85,2.6,1.1))
    p.add('hair_mass','''M-78 217 Q-103 207 -110 177 C-132 154 -132 118 -126 98
        Q-125 66 -105 46 Q-92 21 -60 12 C-22 -10 38 -2 68 24 Q96 45 99 83 Q108 99 102 114
        Q99 89 80 77 Q69 71 55 76 Q24 60 -13 87 L-7 79 Q-26 88 -37 106 L-31 102
        Q-53 123 -51 149 L-54 171 C-59 146 -83 127 -91 149 Q-101 169 -78 193Z''')
    p.lights('sweep','M-100 52 Q-55 -1 13 9','M-118 108 Q-108 70 -81 55',
             'M-113 122 Q-107 97 -85 86','M-97 135 Q-64 139 -36 101',
             'M-92 124 Q-65 120 -49 107','M-30 64 Q4 35 37 62','M13 24 Q45 38 51 66',
             'M36 32 Q50 43 54 58','M68 35 Q85 51 88 73')
    p.add('wisp_L','M-87 75 C-139 90 -144 127 -122 134',(.1,1.55,1.35,.05))
    p.add('nape','M-89 183 C-119 192 -99 222 -118 231',(.1,1.8,1,.04))
    p.add('temple_L','M-39 108 C-37 135 -62 150 -38 172',(.1,1.7,1.05,.08))
    eye(p,'L',13,142,-1.06,1,True,5)
    eye(p,'R',82,142,.64,.97,True,3)
    p.add('bridge','M62 150 Q60 160 76 181 Q81 188 70 191 L63 196',(.08,1.4,2.1,1.5,.1))
    p.add('nostril_L','M44 185 Q44 191 49 190 Q55 188 59 193',(.1,1.45,2.25,.14))
    p.add('nose_base','M56 194 Q61 198 66 194',(.1,1.45,.2))
    p.add('mouth','M25 223 Q29 228 40 227 Q52 226 58 228 Q64 226 70 227 Q79 227 82 224', (1,2.8,1.3,1.7,1.3,2.2,.4))
    p.add('lip_bow','M34 226 Q49 219 54 222 L59 223 Q65 219 75 225',(.06,1.05,1,.9,.08))
    p.add('lower_lip','M42 236 Q57 242 69 236',(.1,1.6,.1))


def woman_side(p):
    bun(p,(-82,8,1.02,1.04))
    ear(p,'L',(-5,157,1,.91),True)
    p.add('jaw','''M-2 197 Q10 223 25 245 Q35 259 58 278 L75 293 Q84 301 97 300
        Q110 298 107 274 Q104 262 109 254 L108 245''',(1.6,2.35,2.55,1.9,2.7,2.4,2,1.8))
    p.add('face_edge','''M81 74 Q95 88 101 115 Q103 122 96 136 Q92 144 99 154
        L120 180 Q126 187 116 191 L105 197 Q103 202 108 213
        Q118 222 109 227 Q115 235 108 245''',(1.2,2.3,2.55,2.05,2.65,1.9,2.1,2.6,2.15))
    p.add('hair_mass','''M-75 226 Q-82 219 -97 214 Q-130 204 -138 173 Q-152 150 -145 110
        Q-147 69 -121 49 Q-103 20 -71 15 C-18 -16 64 1 85 56 Q96 69 94 98
        Q89 78 73 73 L78 76 Q56 70 46 80 Q32 86 15 116 L21 101 Q-2 131 -4 170
        C-19 136 -37 132 -44 150 Q-49 171 -30 192 Q-47 211 -65 212Z''')
    p.lights('sweep','M-109 50 Q-49 -5 18 15','M-71 36 Q-45 19 -14 21',
             'M-132 90 Q-140 131 -115 162','M-130 152 Q-124 173 -104 183',
             'M-103 91 Q-53 146 9 106','M-73 96 Q-28 120 12 94',
             'M-33 49 Q14 36 49 63','M20 27 Q56 36 66 62','M57 37 Q70 46 75 63')
    p.add('wisp_L','M-125 89 C-166 110 -162 149 -138 160',(.1,1.5,1.3,.1))
    p.add('nape','M-98 203 C-138 196 -117 240 -140 234',(.1,1.7,1.1,.07))
    p.add('temple_L','M8 118 C-11 151 16 160 4 181',(.1,1.7,1,.1))
    profile_eye(p,74,True)
    p.add('nostril_L','M88 185 Q87 191 92 190 Q96 188 100 193',(.1,1.4,2.4,.15))
    p.add('mouth','M78 224 Q88 228 98 227 L110 227',(.7,2.65,1.3,1.8))
    p.add('lip_bow','M87 226 Q104 217 110 220',(.08,1.15,.12))
    p.add('lower_lip','M96 237 Q102 240 110 237',(.12,1.45,.1))


def drawings():
    rows = []
    for i, row in enumerate(((man_front,man_turn,man_side),(woman_front,woman_turn,woman_side))):
        rows.append([])
        for j, build in enumerate(row):
            p = Drawing()
            neck(p, bool(i), j)
            build(p)
            rows[i].append(p)
    return rows


# Draw the very same Beziers to the press-ready plate and to SVG.
def commands(mark):
    x, y, sx, sy = mark.frame
    for kind, coords in re.findall(r'([MLQCZ])([^MLQCZ]*)',mark.path):
        data = np.array(coords.split(), float).reshape((-1, 2))
        assert len(data) == dict(M=1,L=1,Q=2,C=3,Z=0)[kind], mark.name
        yield kind, data * (sx,sy) + (x,y)


def sample(mark):
    chunks = []
    for cmd, end in commands(mark):
        if cmd == 'Z':
            break
        if cmd == 'M':
            chunks.append(end)
            continue
        a = np.vstack([chunks[-1][-1],end])
        length = np.linalg.norm(np.diff(a, axis=0),axis=1).sum()
        t = np.linspace(0,1, max(4, int(length*1.6)))[:,None,None]
        while a.shape[-2] > 1:
            a = (1-t)*a[..., :-1,:] + t*a[..., 1:,:]
        chunks.append(a[1:,0])
    return np.vstack(chunks)


def outline(points, pressure):
    dist = np.r_[0, np.linalg.norm(np.diff(points,axis=0),axis=1).cumsum()]
    widths = PchipInterpolator(np.linspace(0,1,len(pressure)),pressure)(dist/dist[-1])
    tang = np.gradient(points,axis=0)
    side = tang[:,::-1] * (-1,1) / np.linalg.norm(tang,axis=1)[:,None]
    off = side * widths[:,None]*.5
    return np.vstack([points+off, (points-off)[::-1]])


def cell(p, label, scale):
    k = 3
    w,h = np.multiply(CELL,scale).astype(int)
    canvas = np.full((h*k,w*k),255,np.uint8)
    for m in p.values():
        pts = sample(m)
        if m.pressure:
            pts = outline(pts,m.pressure)
        xy = np.rint(((pts+ORIGIN)*scale*k-.5)*16).astype(np.int32)
        cv2.fillPoly(canvas,[xy],m.color,shift=4)
    img = Image.fromarray(cv2.resize(canvas,(w,h),interpolation=cv2.INTER_AREA))
    font = ImageFont.load_default(round(10*scale))
    ImageDraw.Draw(img).text((w/2, (ORIGIN[1]+403)*scale),label,fill=65,font=font,anchor='mm')
    return img


def sheet(rows, scale, labels=LABELS):
    w,h = np.multiply(CELL,scale).astype(int)
    img = Image.new('L',(w*3,h*2),255)
    for i,row in enumerate(rows):
        for j,p in enumerate(row):
            img.paste(cell(p,labels[j],scale),(j*w,i*h))
    return img



def revise_structure(rows):
    """Second pass. Redraw joins and move the jaw corners back."""
    a,b,c = rows[0]
    d,e,f = rows[1]

    def redraw(p, **paths):
        for name,path in paths.items():
            p[name] = replace(p[name],path=path)

    redraw(a,
        beard_mass='''M-90 135 Q-87 165 -79 182 L-78 176 Q-76 194 -63 211 L-64 205 L-55 220
        Q-47 206 -25 204 Q-1 197 1 205 Q4 198 24 204 Q48 207 55 220
        L66 203 L65 209 Q77 192 78 177 L80 183 L90 141 Q90 205 83 242
        Q82 258 40 292 Q25 302 -4 300 Q-28 301 -41 291 Q-80 259 -83 243 Q-90 208 -90 135Z''')
    redraw(b,neck_L='M-79 205 C-72 245 -79 304 -90 329 Q-100 351 -176 375',
        jaw='M-58 195 L-49 244 Q-45 263 25 294 Q50 303 75 297 Q89 293 92 267 L98 222 Q111 181 104 166 L101 151 Q108 127 99 110 L87 67',
        beard_mass='''M-57 136 L-48 158 L-48 152 Q-42 171 -29 180 L-29 175 Q-23 188 0 203 L-4 196 L17 217
        Q26 203 61 201 L64 205 Q70 199 83 204 L98 214 L101 200 Q99 239 94 270
        Q90 295 75 298 Q53 303 25 295 Q-44 267 -50 244 L-57 196Z''')
    redraw(c,jaw='M0 201 L7 245 Q9 262 44 277 Q66 289 74 295 Q95 302 109 297 Q118 295 112 274 L108 247',
        face_edge='M85 64 Q94 91 102 109 Q107 118 99 134 Q96 140 100 148 L124 179 Q131 187 121 191 L112 197 L113 213',
        beard_mass='''M0 143 L11 165 L10 158 Q17 175 36 188 L32 181 Q61 201 71 218
        Q76 207 103 201 Q119 196 118 216 L116 222 L111 220 L106 243 L114 274
        Q120 299 105 300 Q87 301 67 295 L27 280 Q6 272 4 247 L0 201Z''',
        neck_R='M54 287 C35 315 32 342 39 359 L73 380',
        tendon_L='M-41 227 Q-32 293 2 353')

    redraw(d,
        neck_L='M-55 260 Q-49 318 -57 338 Q-66 355 -162 378',
        neck_R='M55 260 Q49 322 57 338 Q66 354 165 379',
        jaw='''M-84 130 Q-87 173 -78 207 Q-70 239 -61 253 Q-46 273 -20 294 Q-13 300 0 300
        Q12 300 21 294 Q49 271 62 252 Q70 238 78 207 Q87 175 83 128''')
    redraw(e,neck_R='M44 298 Q40 327 53 348 Q66 362 124 379',
        jaw='''M-51 199 Q-45 232 -29 248 Q-8 271 34 295 Q44 301 58 299
        Q68 298 76 286 Q93 263 97 238 L101 216 Q112 187 104 166 Q99 153 102 142
        Q108 123 100 105 L86 68''',
        far_hoop='M103 211 C119 213 115 240 98 236',
        far_hoop_return='M102 214 Q114 226 99 232',
        nape='M-93 193 C-124 199 -95 224 -118 231')
    redraw(f,jaw='''M-3 197 Q9 231 20 246 Q31 258 58 278 L73 291 Q84 301 97 300
        Q113 298 107 274 Q104 262 109 254 L108 245''',
        neck_R='M58 278 C32 302 22 335 30 356 L65 379')
    for p in (d,e,f):
        redraw(p,bun='''M-58 42 Q-87 21 -78 -9 Q-80 -27 -61 -37 Q-55 -53 -33 -54 Q-17 -68 3 -62
            Q23 -67 39 -53 Q59 -51 68 -31 Q85 -21 81 0 Q88 16 62 32 Q-5 19 -31 55Z''')
    for p in (b,c,e,f):
        # Let the whole near ear mask hair behind it, right to the lobe.
        mark = p['ear_L']
        tmp = Drawing()
        for key,m in p.items():
            if key in ('ear_L','helix_L','concha_L','hoop_L','hoop_return_L'):
                continue
            tmp[key]=m
            if key=='hair_mass':
                tmp.add('ear_reserve_L',mark.path+' L1 1Z',(),WHITE,mark.frame)
                for key2 in ('ear_L','helix_L','concha_L','hoop_L','hoop_return_L'):
                    if key2 in p:
                        tmp[key2]=p[key2]
        p.clear()
        p.update(tmp)



def adjust(p, name, path=None, widths=None, dx=0, dy=0, sx=1, sy=1):
    m = p[name]
    x,y,u,v = m.frame
    p[name] = replace(m,path=path or m.path,pressure=widths or m.pressure,
                      frame=(x+dx,y+dy,u*sx,v*sy))


def revise_features(rows):
    """Third pass. Give the far eye air, relax the expression, rebalance thirds."""
    a,b,c = rows[0]
    d,e,f = rows[1]
    adjust(b,'neck_L','M-79 191 C-72 245 -79 304 -90 329 Q-100 351 -176 375')
    hair_returns = (
        ' L-69 161 L-81 184 L-76 202Z',
        ' L-18 162 L-26 193 Q-40 202 -49 202 L-46 204 L-66 207Z',
        ' L-63 154 L-74 186 L-70 214Z',
        ' L-20 151 L-30 192 Q-47 211 -65 212Z')
    for p, back in zip((b,c,e,f), hair_returns):
        # Bury hair behind the reserve instead of trying to butt two curves.
        m=p['hair_mass']
        adjust(p,'hair_mass',m.path.rsplit('C-',1)[0] + back)
        adjust(p,'concha_L','M-11 5 Q-23 16 -13 26 L-7 32 Q-16 32 -20 26',(.2,1.95,2.55,1,.04))
    for p in (a,b,d,e):
        female = p is d or p is e
        for side in ('L','R'):
            def change(part,*args,**kwargs):
                adjust(p,part+'_'+side,*args,**kwargs)
            if female:
                change('brow','M-25 -21 Q-26 -25 -20 -26 Q-5 -30 7 -33 Q19 -35 32 -23 Q19 -31 10 -29 Q2 -27 -16 -21 Q-24 -18 -25 -21Z')
                change('upper_lid','M-23 6 Q-14 -11 3 -10 Q19 -9 30 -15 L25 -9 L32 -10 Q26 -5 21 -3 Q19 1 16 3 Q18 -4 6 -6 C-6 -8 -15 -4 -23 6Z')
                change('lower_lid','M-17 6 Q-6 10 4 9 Q17 8 21 -3',(.05,1.1,1.45,1.9))
                change('iris','M-10 -6 C-12 13 12 13 10 -7 Q0 -9 -10 -6Z',sx=.96)
            else:
                change('brow','M-30 -15 Q-30 -23 -21 -25 Q-2 -30 10 -32 Q24 -32 35 -14 Q25 -23 13 -21 Q2 -20 -22 -15 Q-29 -13 -30 -15Z')
                change('brow_tip','M-33 -15 L-29 -23')
                change('upper_lid','M-23 4 Q-16 -8 3 -8 Q15 -8 26 2 Q14 -5 5 -5 Q-11 -5 -23 4Z')
                change('lower_lid','M-16 5 Q6 12 21 0',(.05,1.15,1.15,.05))
                change('iris','M-9 -5 C-10 10 10 11 9 -5 Q-1 -7 -9 -5Z')
            change('spark',sx=.84,sy=.84)
            if (p is b or p is e) and side=='R':
                for key in ('crease','upper_lid','lower_lid','brow','lash' if female else 'brow_tip'):
                    change(key,dx=-2.4,sx=.96)
                change('iris',dx=-3.2,sx=.88)
                change('spark',dx=-3.2)
    for p in (c,f):
        adjust(p,'upper_lid_L',dy=1)
        adjust(p,'iris_L','M1 -5 Q-3 3 6 6 Q11 3 8 -5Z',dy=-.2)
        adjust(p,'lower_lid_L','M-15 0 Q-5 6 10 7',(1.6,1.2,.05))
    adjust(c,'brow_L','M-37 -15 Q-8 -39 8 -26 Q15 -21 14 -15 Q-2 -25 -37 -15Z')
    adjust(f,'brow_L','M-35 -20 Q-9 -41 8 -27 L12 -19 Q-5 -30 -35 -20Z')
    adjust(c,'face_edge','M85 64 Q94 91 102 109 Q107 118 99 134 Q96 140 100 148 Q110 163 124 179 Q131 187 121 191 L112 197 L113 213')
    adjust(f,'face_edge','M81 74 Q95 88 101 115 Q103 122 96 136 Q92 145 99 154 Q110 171 120 179 Q126 186 116 191 L105 197 Q104 207 110 214 Q117 222 109 227 Q115 236 108 245')
    adjust(f,'jaw','M-3 197 Q9 231 20 246 Q31 258 58 278 L73 291 Q84 300 97 300 Q113 297 107 274 Q104 262 108 252 L108 245')
    adjust(f,'lip_bow','M87 226 Q104 217 110 220',(.08,1.05,.06))

    adjust(b,'wing','M43 177 Q34 191 49 192',(.05,1.7,.15))
    adjust(b,'mouth','M26 224 C34 229 47 225 60 228 Q67 226 74 227 Q81 228 87 225',(.2,2.6,1.45,1.7,1.25,2,.1))
    adjust(a,'mouth','M-39 224 Q-34 228 -17 227 Q-6 226 1 228 Q7 226 17 227 Q33 228 39 224')
    # Re-space all the guides together, including their attached control points.
    for row in rows:
        for p in row:
            for key,m in p.items():
                if key.startswith(('bun','sweep','curl')):
                    continue
                x,y,s,t=m.frame
                if y == 142:
                    adjust(p,key,dy=7)
                elif y:
                    adjust(p,key,dy=6)
                else:
                    def remap(y0):
                        return np.interp(y0,[-100,0,72,142,197,227,300,400],[-100,0,68,*GUIDES,400])
                    d=''
                    for cmd,xy in commands(m):
                        d+=cmd+' '.join(f'{u:g} {remap(v):.2f}' for u,v in xy)
                    adjust(p,key,d)



def finish(rows):
    """Fourth pass. Break symmetry at the hairline, brows, lips and flyaways."""
    a,b,c = rows[0]
    d,e,f = rows[1]
    adjust(a,'muzzle','''M-46 234 Q-44 223 -30 222 Q-10 221 -1 217 Q7 220 19 220 Q41 220 44 230
        Q46 245 35 255 L36 251 L26 262 L28 257 L23 260 Q21 253 14 250 L20 245
        Q3 249 -20 245 L-13 250 Q-19 253 -22 260 L-25 257 L-27 262 L-34 255 L-32 260 Q-45 251 -46 234Z''')
    adjust(b,'muzzle','''M23 232 Q26 222 47 221 L62 217 Q65 220 76 220 Q90 220 90 232
        Q89 252 79 259 L80 255 L74 259 L68 250 L75 245 Q61 249 45 244 L52 249
        Q47 253 46 261 L42 257 L42 261 Q23 253 23 232Z''')
    adjust(c,'muzzle','''M78 231 Q81 222 109 220 L114 226 L108 245 L95 245 L101 250 L96 258 L93 255
        L92 260 Q77 252 78 231Z''')
    adjust(a,'brow_L',dy=-1.65,sy=1.02)
    adjust(a,'brow_R',dy=.3,sx=.975)
    adjust(d,'brow_L',dy=-2.5,sx=.98)
    adjust(d,'brow_R',dy=.3,sx=.94)
    adjust(d,'mouth','M-31 229 Q-27 233 -12 232 L0 233 Q7 231 15 232 Q26 232 31 227',(.15,2.8,1.3,1.75,1.1,2.75,.4))
    adjust(b,'bridge','M61 150 Q64 162 78 181 Q86 191 74 194 L65 201',(.05,1.45,2.2,2.1,.85))
    adjust(c,'lip_edge','M110 221 Q118 226 111 232 Q116 237 109 243 L108 250')
    for p in (a,b):
        p.add('lid_accent_L','M-21 11 Q-13 15 -6 14',(.04,1.02,.05),frame=p['upper_lid_L'].frame)
        p.add('brow_flick_L','M-20 -24 Q-11 -29 1 -32',(.07,1.55,.05),frame=p['brow_L'].frame)
    a.add('forelock','M-39 48 Q-28 58 -19 49 L-16 46 Q-24 52 -30 47Z')
    a.add('temple','M76 69 L69 57 L79 67 L80 75 L85 83 L82 97Z')
    a.add('curl_edge','M-91 47 Q-96 39 -78 32 Q-71 19 -62 22',(.05,1.45,1.65,.05))
    a.lights('edge','M-101 82 Q-105 70 -98 65','M-26 8 Q-20 1 -10 4','M45 12 Q57 11 60 20')
    b.add('forelock','M9 53 Q14 58 27 51 L23 47Z')
    b.add('curl_edge','M-107 65 Q-108 51 -95 43 Q-89 28 -80 30',(.04,1.55,1.35,.03))
    b.lights('edge','M-113 92 Q-114 81 -108 78','M20 4 Q28 1 37 10','M85 43 Q93 46 93 54')
    c.add('forelock','M37 55 Q42 62 50 53 L51 50Z')
    c.add('curl_edge','M-125 75 Q-129 66 -114 51 Q-113 42 -101 39',(.04,1.55,1.25,.03))
    c.lights('edge','M-124 146 Q-131 137 -128 126','M-52 15 Q-49 7 -34 7','M62 26 Q74 26 79 36')
    for p in (a,b,c):
        adjust(p,'beard_light_0',widths=(.1,1.85,.1),dy=5)
        adjust(p,'beard_light_1',dy=5)
    a.lights('whisker','M-36 215 Q-30 209 -23 209','M7 210 L13 217','M-71 259 L-64 268')
    b.lights('whisker','M33 216 Q38 211 45 210','M70 210 L77 217','M-44 246 L-40 255')
    c.lights('whisker','M82 220 Q85 215 94 212','M12 257 Q14 263 20 268')
    # Different locks face us as the knot turns. Its footprint moves to the nape.
    adjust(e,'bun_light_2','M-17 9 C-6 -19 38 -21 41 -46')
    adjust(e,'bun_light_3','M-2 2 Q9 -14 31 -21')
    adjust(e,'bun_light_0','M-62 26 C-86 -1 -54 -40 -24 -46')
    adjust(e,'bun_loop','M-53 -44 Q-96 -38 -74 10')
    adjust(f,'bun','''M-35 56 Q-68 51 -72 24 Q-86 14 -77 -13 Q-78 -29 -57 -43
        Q-48 -54 -31 -55 Q-9 -70 14 -59 Q34 -59 47 -43 Q67 -43 75 -16 L69 13Z''')
    adjust(f,'bun_loop','M-49 -46 C-90 -48 -94 2 -74 15')
    adjust(f,'bun_loop_R','M-80 -15 Q-100 17 -65 30')
    adjust(f,'bun_light_0','M-63 28 Q-79 -10 -45 -36')
    adjust(f,'bun_light_1','M-57 12 Q-62 -8 -48 -23')
    adjust(f,'bun_light_2','M-47 31 C-49 -13 19 -16 15 -53')
    adjust(f,'bun_light_3','M-33 14 Q-27 3 -8 -6')
    adjust(f,'bun_light_4','M-22 20 Q39 0 38 -38')
    adjust(f,'sweep_light_0','M-119 50 C-81 6 -15 -7 18 15')
    adjust(e,'sweep_light_0','M-110 64 Q-57 -4 12 8')
    adjust(d,'sweep_light_0','M-93 68 C-68 7 -18 -2 24 6')
    adjust(d,'wisp_R','M97 123 C72 160 132 176 106 212',(.1,1.65,1.1,.05))
    adjust(d,'temple_L','M-43 73 C-82 82 -62 127 -88 133',(.1,1.6,1.2,.1))
    adjust(e,'wisp_L','M-93 78 C-152 91 -144 138 -119 133',(.08,1.65,1.2,.05))
    adjust(e,'temple_L','M-31 99 C-34 130 -67 157 -36 180',(.1,1.8,1.15,.08))
    e.add('loose_lock','M-100 114 C-155 124 -128 165 -144 176',(.05,1.6,1.15,.03))
    f.add('loose_lock','M-114 190 Q-151 186 -145 207',(.1,1.55,.04))
    for p in (d,e,f):
        adjust(p,'tendon_L',widths=(.05,1.05,.04))
        adjust(p,'tendon_R',widths=(.08,1.04,.02))


def cleanup(rows):
    """Lift the pen at the chin, including on the unfilled construction sheet."""
    a,b,c=rows[0]
    d,e,f=rows[1]
    adjust(b,'neck_R','M58 299 Q56 326 66 346 Q76 361 131 380',(2.3,2.55,1.7,1.05,.04))
    adjust(b,'neck_L','M-79 196 C-73 243 -77 299 -89 328 Q-96 348 -176 375',(2.1,2.6,1.85,2.4,1.4,.05))
    adjust(d,'neck_L','M-55 263 C-52 285 -49 327 -58 339 Q-70 357 -162 378',(2.25,2.5,1.85,2,1.25,.05))
    adjust(d,'neck_R','M55 263 Q49 322 57 338 Q66 354 165 379',(2.35,2,2.45,1.95,1.4,.06))
    adjust(d,'jaw',widths=(1.65,2.75,1.85,2.45,1.9,2.75,2,2.5,1.7,2.5,1.45))
    adjust(e,'neck_R','M44 298 Q40 327 53 348 Q66 362 124 379',(2.2,2.4,1.8,1.4,.04))
    adjust(e,'sweep_light_1','M-118 108 Q-111 84 -93 68')
    for p in (c,f):
        adjust(p,'iris_L','M1 -5 Q-3 3 6 6.9 Q11 3 8 -5Z')
        adjust(p,'neck_R', 'M54 288 C35 316 32 342 40 357 Q46 367 80 383' if p is c else
               'M58 279 C32 302 22 335 30 354 Q34 363 70 381',(2.4,2.6,1.85,2.1,1.35,.05))
    adjust(c,'lip_edge','M110 220 Q118 226 111 232 Q116 237 109 243 L108 252',(1.9,2.85,2.5,2.7))
    adjust(f,'jaw',widths=(1.65,2.6,1.7,2.05,2.8,2.25,2.6,1.9))
    adjust(f,'sweep_light_0','M-110 45 C-78 8 -15 -7 18 15')
    adjust(f,'bun_light_4','M-22 14 Q39 -1 38 -38')


def stages(p, turned):
    """Keep the working cross, mask and jaw. Add the actual feature paths in rough."""
    guides = Drawing()
    for i,height in enumerate(GUIDES):
        guides.add(f'level_{i}',f'M-174 {height} L174 {height}',(.1,.88,.1),170)
    if turned:
        ball = 'M-5 13 C54 13 99 56 99 117 C99 180 51 226 -5 226 C-63 226 -108 178 -108 117 C-108 55 -62 13 -5 13'
        meridian = 'M-7 13 C37 23 62 87 60 149 Q60 225 53 300'
        side = 'M-22 60 Q-58 80 -57 157 L-17 187 L0 268'
        cheek = 'M-57 157 L-13 143 L36 151 L61 149 L102 149'
        muzzle = 'M-17 187 L15 215 L27 272 M96 178 L84 218 L78 280'
    else:
        ball = 'M0 14 C56 14 100 57 100 114 C100 170 56 214 0 214 C-55 214 -100 169 -100 114 C-100 58 -56 14 0 14'
        meridian = 'M0 14 L0 300'
        side = 'M-84 154 Q-88 46 0 46 Q89 46 84 154'
        cheek = 'M-84 149 L84 149'
        muzzle = 'M-84 160 L-48 195 L-36 282 M84 160 L48 195 L36 282'
        guides.add('bun_axis','M-57 32 C-109 -73 102 -75 57 32',(.4,1.35,.5),120)
    for name,d in [('ball',ball),('turn',meridian),('plane',side),('eye_line',cheek),('cheek',muzzle)]:
        for i,segment in enumerate(d.split('M')[1:]):
            guides.add(f'{name}_{i}','M'+segment,(.6,1.45,.65),80 if name in ('ball','turn','eye_line') else 144)
    for name in ('neck_L','neck_R','jaw','ear_L','ear_R'):
        if name in p:
            guides[name] = replace(p[name],pressure=(1.1,1.8,1.25),color=44)
    rough = Drawing()
    for key,m in guides.items():
        rough[key]=replace(m,color=205)
    for name,m in p.items():
        if '_light_' in name or name.startswith(('spark','ear_reserve','curl_edge','whisker','brow_flick','forelock','lid_accent','loose_lock')):
            continue
        if name in ('hair_mass','beard_mass','bun','muzzle'):
            # Omit closing segments buried behind the ear and the crown.
            path=m.path.rstrip('Z')
            if name=='hair_mass' and turned:
                path=path.split('L-69 ')[0]
            elif name=='bun':
                path=path.split('Q-5 ')[0]
            rough[name]=replace(m,path=path,pressure=(.8,1.42,.8),color=58)
        elif m.pressure:
            rough[name]=replace(m,pressure=tuple(t*.74 for t in m.pressure),color=49)
        else:
            rough[name]=replace(m,color=62)
    return guides,rough,p


def svg_coords(a):
    return ' '.join(f'{v:.3f}'.rstrip('0').rstrip('.') for v in a.ravel())


def cubic_chain(points):
    """Compact editable cubics for the two sides of a pressure stroke.
    Subdivide at the worst fitting sample. The spine stays exact in the SVG.
    """
    if len(points)<5:
        return 'L'+svg_coords(points[1:])
    t=np.linspace(0,1,len(points))[:,None]
    u=1-t
    ends=u**3*points[0]+t**3*points[-1]
    matrix=np.hstack([3*u*u*t,3*u*t*t])
    controls=np.linalg.lstsq(matrix,points-ends,rcond=None)[0]
    err=np.linalg.norm(ends+matrix@controls-points,axis=1)
    i=err.argmax()
    if err[i] < .048:
        return 'C'+svg_coords(controls)+' '+svg_coords(points[-1])
    return cubic_chain(points[:i+1])+cubic_chain(points[i:])


def svg_mark(m, prefix):
    group=prefix+'-'+m.name
    color='#'+f'{m.color:02x}'*3
    spine=''.join(cmd+svg_coords(data) for cmd,data in commands(m))
    yield f'      <g id="{group}" fill="{color}">'
    if m.pressure:
        poly=outline(sample(m),m.pressure)
        n=len(poly)//2
        path=('M'+svg_coords(poly[0])+cubic_chain(poly[:n])+
              'L'+svg_coords(poly[n])+cubic_chain(poly[n:])+'Z')
        pressure=' '.join(str(w) for w in m.pressure)
        yield (f'        <path id="{group}-spine" display="none" fill="none" stroke="{color}" '
               f'stroke-width="{max(m.pressure)}" data-widths="{pressure}" d="{spine}"/>')
    else:
        path=spine
    yield f'        <path d="{path}"/>'
    yield '      </g>'


def write_svg(rows, scale):
    w,h = CELL
    x,y = ORIGIN
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{round(3*w*scale)}" height="{round(2*h*scale)}" viewBox="0 0 {3*w} {2*h}">',
         '  <rect width="100%" height="100%" fill="white"/>']
    for i,character in enumerate(('man','woman')):
        out.append(f'  <g id="{character}">')
        for j,view in enumerate(VIEWS):
            prefix=character+'-'+view
            out.append(f'    <g id="{prefix}" transform="translate({j*w+x} {i*h+y})">')
            for m in rows[i][j].values():
                out.extend(svg_mark(m,prefix))
            out.append(f'      <text x="0" y="407" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#414141">{LABELS[j]}</text>')
            out.append('    </g>')
        out.append('  </g>')
    (OUT/'heads.svg').write_text('\n'.join(out+['</svg>','']),encoding='utf-8')


def build_heads(keep_reviews=False):
    """Return the editable rows. Each part has a path, pen profile and local frame."""
    data=drawings()
    for i,correction in enumerate((revise_structure, revise_features, finish, cleanup),1):
        if keep_reviews:
            sheet(data,1.2).save(OUT/f'review-{i:02d}.png')
        correction(data)
    return data



def write_lesson(rows):
    def span(part):
        return np.ptp(sample(part)[:,0])/GUIDES[-1]

    def pair(key):
        return ' | '.join(f'{span(row[0][key]):.3f}' for row in rows)

    def lid_ratio(row):
        turn = row[1]
        return span(turn['upper_lid_R']) / span(turn['upper_lid_L'])

    text = f"""# 001 · Drawing a level turn

## Place the cross first

1. Cross the cranial ball with a level eye line and a curved centre line. On the turned man the centre reaches x = 60 at the eyes and returns to 53 at the chin. This sets the space for the far eye.
2. Hang the jaw from the ear root just below the eyes. Give the man a steep drop and long shelf under the beard. Turn the woman's cheek inward earlier. Flatten the chin so the diagonals never meet at a point.
3. Check the neck against the bare jaw. Set the near lid, nose base and mouth seam. Fit the far lid between bridge and cheek.
4. Add the dark shapes. At thumbnail size, cover the features and check whether the hair still describes the turn.

## Proportions in these drawings

H is 300 drawing units from the main crown to chin. Measure down from the crown. The front bun rises another 0.21 H. The shared guides are at {GUIDES[0]/300:.3f} H for eyes, {GUIDES[1]/300:.3f} for nose base, {GUIDES[2]/300:.3f} for mouth and 1.000 for chin. Let mouth corners lift a few units.

| Front span ÷ H | Man | Woman |
|---|---:|---:|
| Hair excluding bun | {pair('hair_mass')} |
| Face across jaw path, excluding ears | {pair('jaw')} |
| Upper lid including lash | {pair('upper_lid_L')} |
| Mouth seam | {pair('mouth')} |

## Where the pen bears down

- **Eyes.** Let the top lid cover the iris. Leave a fine, incomplete lower arc and one pin of white. In profile, draw a wedge with a narrow iris tucked under its forward end. Keep the nose clear of the lid.
- **Weight.** Press to 2–3 units at overlaps and jaw turns. Ease down to 1–1.6 on the ear fold, lip and tendons, then lift almost to zero. Give the brow a broad root and draw the tail in one sweep.
- **Hair.** Use uneven groups of curls on the silhouette. Cut short hooks into the black. Pull longer cuts toward the bun and wrap a second set around the knot. Keep the beard connected through the sideburn and cut one white opening around the lips.

## Carry it into the rig

The existing solid is useful for pose. Depth and region changes decide where contours appear. They can't tell where a lower lid should lift or a cheek line should stop. The hair routine omits the fill. The front eye patch narrows against the relief while the lid line is clipped separately, so the two can part in profile. Keep the pivot and jaw hinge. Use projected landmarks to place authored strokes.

Call `build_heads()` for two rows of part dictionaries. L and R follow the front drawing on the page. Each part has a local frame. The SVG shows pressure outlines and keeps their editable centre lines hidden inside the same groups.

Use front, three-quarter and profile as keys. Match corners, iris centre, ear root and jaw angle first. Interpolate handles relative to those points. At three-quarter the far lid spans {lid_ratio(rows[0]):.0%} of the near one on the man and {lid_ratio(rows[1]):.0%} on the woman. Hide the far eye as the bridge overtakes it. Switch to the profile wedge and move the nose edge onto the silhouette. Check the intervening poses for sliding pupils and popping hair.

## Still weak

The curls repeat too regularly. The beard looks sculpted. The woman's far lashes almost meet her cheek contour. The ink is smoother than the target. The turn between keys remains untested.
"""
    (OUT/'LESSON.md').write_text(text, encoding='utf-8')


if __name__ == '__main__':
    rows=build_heads(keep_reviews=True)
    scale=2.4
    sheet(rows,scale).save(OUT/'heads.png')
    process=[stages(rows[0][1],True),stages(rows[1][0],False)]
    sheet(process,scale,('CONSTRUCTION','ROUGH','CLEAN')).save(OUT/'passes.png')
    write_svg(rows,scale)
    write_lesson(rows)
