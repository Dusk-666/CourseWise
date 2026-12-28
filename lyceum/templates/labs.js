function lab(k){
 let el=$('lab')
 if(k==='crypto'||k==='os'){
 let items=k==='crypto'?['成绩只给本人看','核对老师的签名','截止前能交卷']:['长任务先执行','短任务先执行']
 el.innerHTML='<div>'+items.map((x,i)=>'<button>'+x+'</button>').join('')+'</div><div id="result" aria-live="polite"></div>'
 let bs=el.querySelectorAll('button');bs.forEach((b,i)=>b.onclick=()=>{
 bs.forEach(t=>t.classList.toggle('selected',b===t))
 $('result').innerHTML=k==='crypto'?['<strong>机密性 · Confidentiality</strong><p>系统先确认访问者身份，再检查成绩的归属。传输过程中还要保护内容。</p>','<strong>来源认证与完整性</strong><p>先确认验证公钥属于老师，再验签。修改过的通知无法通过原签名的验证。</p>','<strong>可用性 · Availability</strong><p>高峰期要有足够容量，单台机器故障时还需要可接替的服务。</p>'][i]:
 '<p>'+(i?'<span style="width:20%">短 2</span><span style="width:80%">长 8</span>':'<span style="width:80%">长 8</span><span style="width:20%">短 2</span>')+'</p><strong>平均等待时间 = (0 + '+(i?2:8)+') ÷ 2 = '+(i?1:4)+' 毫秒</strong>'
 });bs[0].click();return}
 let [name,min,max,step,start]=({ml:['惩罚系数 λ',0,10,.1,1],metric:['找回的坏件数（另有 9 件误报）',0,10,1,6],pwm:['高电平格数',0,10,1,5],adc:['输入电压 / V',0,3.3,.01,1.65],addr:['逻辑地址 / 字节',0,16383,1,4100],cloud:['服务器台数',1,25,1,10],uptime:['每月允许中断的比例（百万分之几）',1,2000,1,1000]})[k]
 el.innerHTML='<label class="bar" for="slider">'+name+' <strong id="val"></strong></label><input id="slider" type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+start+'"><div id="result" aria-live="polite"></div>'
 function bar(v){return '<div style="background:#e3dfd0;height:12px;margin:12px 0;border-radius:9px"><div style="height:100%;border-radius:9px;background:#388271;width:'+v+'%"></div></div>'}
 function update(){let n=Number($('slider').value),w=2/(1+n),r='';$('val').textContent=n
 if(k==='ml')r='<svg viewBox="0 0 400 166" role="img" aria-label="绿色直线是预测，两点是样本"><path d="M20 83H380 M200 5V160" stroke="#a6ada3"/><path d="M65 '+(83+31*w)+' L335 '+(83-31*w)+'" stroke="#227363" stroke-width="3"/><g fill="#bc7237"><circle cx="65" cy="145" r="5"/><circle cx="335" cy="21" r="5"/></g><g font-size="14" fill="#4c5b52"><text x="76" y="157">(−1, −2)</text><text x="289" y="15">(1, 2)</text><text x="379" y="100">x</text><text x="209" y="14">y</text></g></svg>斜率 <strong>'+w.toFixed(2)+'</strong>　训练均方误差 <strong>'+((w-2)**2).toFixed(2)+'</strong>'
 if(k==='pwm')r='<svg viewBox="0 0 400 90" role="img" aria-label="两个周期的高低电平">'+[0,1].map(i=>'<path d="M'+(i*190+10)+' 70v-50h'+n*19+'v50h'+(10-n)*19+'" fill="none" stroke="#247667" stroke-width="3"/>').join('')+'</svg>占空比 <strong>'+n*10+'%</strong>　每 10 格亮 '+n+' 格。'
 if(k==='adc')r=bar(n/3.3*100)+'理想读数 = min(4095, ⌊'+n+' ÷ 3.3 × 4096⌋) = <strong>'+Math.min(4095,Math.floor(n/3.3*4096))+'</strong><p>⌊ ⌋ 表示只取整数部分。满量程时读数封顶为 4095。</p>'
 if(k==='addr')r='<p>'+n+' = <strong>'+Math.floor(n/4096)+'</strong> × 4096 + <strong>'+n%4096+'</strong></p>'+bar(n%4096/4096*100)+'页号 '+Math.floor(n/4096)+'，页内偏移 '+n%4096+' 字节。'
 if(k==='metric')r='召回率 '+n+' / 10 = '+n*10+'%'+bar(n*10)+'精确率 '+n+' / '+(n+9)+' = '+(n*100/(n+9)).toFixed(1)+'%'+bar(n*100/(n+9))
 if(k==='cloud')r=bar(Math.min(100,n*5))+'每秒可处理 '+n*100+' 个请求。'+(n<20?'每秒新增积压 <strong>'+(2000-n*100)+'</strong> 个，10 分钟共积压 '+((2000-n*100)*600).toLocaleString()+' 个。':'没有新增积压，每秒还剩 '+(n*100-2000)+' 个请求的处理余量。')
 if(k==='uptime')r='可用性 <strong>'+(100-n/10000).toFixed(4)+'%</strong>　30 天内最多中断 <strong>'+(43200*n/1e6).toFixed(3)+'</strong> 分钟。'
 $('result').innerHTML=r}
 $('slider').oninput=update;update()
}
