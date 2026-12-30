from PIL import Image, ImageDraw, ImageFont
import json, os, re, zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
BASE_URL = os.environ.get('BADGE_BASE_URL','__BASE__')
IMG = os.path.join(BASE, 'badges')
os.makedirs(IMG, exist_ok=True)
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
H = 192  # badge picture height, 2x of the 96px packs use

# (group_id, group_name, group_color, [(id, label, pattern, accent)])
GROUPS = [
 ("resolution","分辨率","#FFBE01",[
   ("8k","8K",r"(?i)(?:^|[^A-Za-z0-9])(?:8K|4320p)(?=$|[^A-Za-z0-9])",True),
   ("4k","4K",r"(?i)(?:^|[^A-Za-z0-9])(?:4K|2160p|UHD)(?=$|[^A-Za-z0-9])",True),
   ("1080p","1080p",r"(?i)(?:^|[^A-Za-z0-9])(?:1080p|FHD)(?=$|[^A-Za-z0-9])",False),
   ("720p","720p",r"(?i)(?:^|[^A-Za-z0-9])720p(?=$|[^A-Za-z0-9])",False),
   ("480p","480p",r"(?i)(?:^|[^A-Za-z0-9])(?:480p|SD)(?=$|[^A-Za-z0-9])",False),
 ]),
 ("hdr","HDR / 杜比视界","#7F8CFF",[
   ("dolby-vision","Dolby Vision",r"(?i)(?:^|[^A-Za-z0-9])(?:Dolby[ ._-]?Vision|DoVi|DV|杜比视界)(?=$|[^A-Za-z0-9])",True),
   ("hdr10plus","HDR10+",r"(?i)(?:^|[^A-Za-z0-9])HDR10(?:\+|Plus)(?=$|[^A-Za-z0-9])",False),
   ("hdr10","HDR10",r"(?i)(?:^|[^A-Za-z0-9])HDR10(?![+A-Za-z0-9])",False),
   ("hdr-vivid","HDR Vivid",r"(?i)(?:^|[^A-Za-z0-9])HDR[ ._-]?Vivid(?=$|[^A-Za-z0-9])",False),
   ("hlg","HLG",r"(?i)(?:^|[^A-Za-z0-9])HLG(?=$|[^A-Za-z0-9])",False),
   ("hdr","HDR",r"(?i)(?:^|[^A-Za-z0-9])HDR(?![0-9A-Za-z+]|[ ._-]Vivid)",False),
 ]),
 ("codec","视频编码","#67C7E8",[
   ("av1","AV1",r"(?i)(?:^|[^A-Za-z0-9])AV1(?=$|[^A-Za-z0-9])",False),
   ("hevc","HEVC",r"(?i)(?:^|[^A-Za-z0-9])(?:HEVC|H[ ._-]?265|x265)(?=$|[^A-Za-z0-9])",False),
   ("avc","H.264",r"(?i)(?:^|[^A-Za-z0-9])(?:AVC|H[ ._-]?264|x264)(?=$|[^A-Za-z0-9])",False),
   ("vp9","VP9",r"(?i)(?:^|[^A-Za-z0-9])VP9(?=$|[^A-Za-z0-9])",False),
 ]),
 ("bit-depth","色深","#D99DFF",[
   ("12bit","12bit",r"(?i)(?:^|[^A-Za-z0-9])12[ ._-]?bit(?=$|[^A-Za-z0-9])",False),
   ("10bit","10bit",r"(?i)(?:^|[^A-Za-z0-9])10[ ._-]?bit(?=$|[^A-Za-z0-9])",False),
 ]),
 ("frame-rate","帧率","#A9E7FF",[
   ("120fps","120fps",r"(?i)(?:^|[^A-Za-z0-9])120[ ._-]?(?:fps|帧)(?=$|[^A-Za-z0-9])",False),
   ("60fps","60fps",r"(?i)(?:^|[^A-Za-z0-9])60[ ._-]?(?:fps|帧)(?=$|[^A-Za-z0-9])",False),
 ]),
 ("audio","音频格式","#F4A261",[
   ("atmos","Atmos",r"(?i)(?:^|[^A-Za-z0-9])(?:Atmos|杜比全景声)(?=$|[^A-Za-z0-9])",True),
   ("dts-x","DTS:X",r"(?i)(?:^|[^A-Za-z0-9])DTS[ :._-]?X(?=$|[^A-Za-z0-9])",False),
   ("dts-hd","DTS-HD",r"(?i)(?:^|[^A-Za-z0-9])DTS[ ._-]?HD(?:[ ._-]?MA)?(?=$|[^A-Za-z0-9])",False),
   ("truehd","TrueHD",r"(?i)(?:^|[^A-Za-z0-9])TrueHD(?=$|[^A-Za-z0-9])",False),
   ("dts","DTS",r"(?i)(?:^|[^A-Za-z0-9])DTS(?![A-Za-z0-9:._-])",False),
   ("eac3","E-AC-3",r"(?i)(?:^|[^A-Za-z0-9])(?:E[ ._-]?AC[ ._-]?3|DDP|DD\+)(?=$|[^A-Za-z0-9])",False),
   ("ac3","AC-3",r"(?i)(?<![A-Za-z0-9-])(?:AC[ ._-]?3|DD)(?=$|[^A-Za-z0-9])",False),
   ("aac","AAC",r"(?i)(?:^|[^A-Za-z0-9])AAC(?=$|[^A-Za-z0-9])",False),
   ("flac","FLAC",r"(?i)(?:^|[^A-Za-z0-9])FLAC(?=$|[^A-Za-z0-9])",False),
 ]),
 ("channels","声道","#FFD700",[
   ("71","7.1",r"(?:^|[^0-9])7\.1(?=$|[^0-9])",False),
   ("51","5.1",r"(?:^|[^0-9])5\.1(?=$|[^0-9])",False),
   ("20","2.0",r"(?:^|[^0-9])2\.0(?=$|[^0-9])",False),
 ]),
 ("source","片源类型","#27C04F",[
   ("remux","REMUX",r"(?i)(?:^|[^A-Za-z0-9])Remux(?=$|[^A-Za-z0-9])",False),
   ("bluray","BluRay",r"(?i)(?:^|[^A-Za-z0-9])(?:Blu[ ._-]?Ray|BDRip|BDMV)(?=$|[^A-Za-z0-9])",False),
   ("web-dl","WEB-DL",r"(?i)(?:^|[^A-Za-z0-9])WEB[ ._-]?DL(?=$|[^A-Za-z0-9])",False),
   ("webrip","WEBRip",r"(?i)(?:^|[^A-Za-z0-9])WEB[ ._-]?Rip(?=$|[^A-Za-z0-9])",False),
   ("hdtv","HDTV",r"(?i)(?:^|[^A-Za-z0-9])HDTV(?=$|[^A-Za-z0-9])",False),
 ]),
 ("language","语言 / 字幕","#8AB4F8",[
   ("zh-sub","中字",r"(?:中字|中文字幕|简体中文|繁体中文|简繁|CHS|CHT)",False),
   ("mandarin","国语",r"(?:国语|普通话|Mandarin)",False),
   ("cantonese","粤语",r"(?:粤语|广东话|Cantonese)",False),
   ("dual-audio","双语",r"(?:双语|Dual[ ._-]?Audio)",False),
 ]),
]

MATTE = {
    "resolution": (201, 162, 39),
    "hdr": (91, 106, 191),
    "codec": (62, 124, 150),
    "bit-depth": (138, 95, 168),
    "frame-rate": (70, 130, 160),
    "audio": (176, 106, 53),
    "channels": (168, 138, 31),
    "source": (46, 125, 79),
    "language": (84, 110, 168),
}

def render(label, accent, group_id):
    fs = 96
    font = ImageFont.truetype(FONT, fs)
    tmp = Image.new('RGBA',(10,10)); d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0,0), label, font=font)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    pad_x = 52
    W = tw + pad_x*2
    img = Image.new('RGBA',(W,H),(0,0,0,0))
    d = ImageDraw.Draw(img)
    bg = MATTE[group_id] + (255,)
    d.rounded_rectangle([0,0,W-1,H-1], radius=int(H*0.28), fill=bg)
    d.text(((W-tw)/2-bbox[0], (H-th)/2-bbox[1]), label, font=font, fill=(255,255,255,255))
    return img

groups, filters, made = [], [], []
for gid, gname, color, items in GROUPS:
    groups.append({"id":gid,"name":gname,"color":color,"borderColor":"#00000000","isExpanded":True})
    for bid, label, pattern, accent in items:
        re.compile(pattern)
        img = render(label, accent, gid)
        img.save(os.path.join(IMG, bid + '.png'))
        made.append((bid,label,img))
        filters.append({
            "type":"filter","id":bid,"name":label,"pattern":pattern,
            "tagColor":"#00000000","borderColor":"#00000000","textColor":"#FFFFFF",
            "tagStyle":"filled","imageURL":BASE_URL + "/" + bid + ".png?v=2",
            "isEnabled":True,"groupId":gid})

pack = {"groups":groups,"filters":filters}
with open(os.path.join(BASE,'badges.json'),'w',encoding='utf-8') as f:
    json.dump(pack,f,ensure_ascii=False,indent=2)

# preview sheet on dark background, wrapped rows
scale=0.42; gap=18; margin=36; maxw=1400
rows=[]; row=[]; x=margin
for bid,label,img in made:
    w=int(img.width*scale)
    if x+w>maxw-margin and row:
        rows.append(row); row=[]; x=margin
    row.append((img,w)); x+=w+gap
if row: rows.append(row)
rh=int(H*scale)
sheet=Image.new('RGB',(maxw, margin*2+len(rows)*(rh+gap)-gap),(18,20,26))
for r,row in enumerate(rows):
    x=margin; y=margin+r*(rh+gap)
    for img,w in row:
        sheet.paste(img.resize((w,rh),Image.LANCZOS),(x,y),img.resize((w,rh),Image.LANCZOS))
        x+=w+gap
sheet.save(os.path.join(BASE,'preview.png'))

print('badges:',len(made),'groups:',len(groups))
print('preview:',sheet.size)
