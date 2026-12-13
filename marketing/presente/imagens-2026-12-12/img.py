from PIL import Image, ImageDraw, ImageFont
import textwrap
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FR='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
ADS={
 'mae':("Uma música com a\nhistória da sua mãe","Ouça a prévia grátis antes de pagar"),
 'casal':("Ela vai ouvir o nome\ndela cantado","Com a história de vocês na letra"),
 'pai':("O presente que ele\nnunca vai esquecer","Prévia grátis. Só paga se gostar."),
}
def make(k,W,H,out):
    im=Image.open(f'{k}.jpg').convert('RGB')
    r=max(W/im.width,H/im.height); im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=(im.width-W)//2; y=int((im.height-H)*0.25) if H<im.height else 0
    im=im.crop((x,y,x+W,y+H)).convert('RGBA')
    g=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
    gh=int(H*0.46)
    for i in range(gh):
        a=int(235*(i/gh)**1.6); d.line([(0,H-gh+i),(W,H-gh+i)],fill=(25,10,28,a))
    im=Image.alpha_composite(im,g); d=ImageDraw.Draw(im)
    t,s=ADS[k]; fs=int(W*0.088); f=ImageFont.truetype(F,fs); f2=ImageFont.truetype(F,int(W*0.046))
    m=int(W*0.07); lines=t.split('\n')
    ybase=H-int(H*0.075)
    ys=ybase
    while max(d.textlength(l,font=f) for l in lines)>W-2*m: fs-=3; f=ImageFont.truetype(F,fs)
    d.text((m,ys),s,font=f2,fill=(255,154,168),anchor='ls')
    y=ys-int(W*0.075)
    for ln in reversed(lines):
        d.text((m,y),ln,font=f,fill=(255,255,255),anchor='ls'); y-=int(fs*1.12)
    im.convert('RGB').save(out,quality=92)
for k in ADS:
    make(k,1080,1350,f'Presente-I-{k}-feed.jpg'); make(k,1080,1920,f'Presente-I-{k}-story.jpg')
