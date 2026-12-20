const {chromium}=require('playwright'),fs=require('fs'),os=require('os'),path=require('path'),assert=require('assert'),cp=require('child_process');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'course-check-'));
const run=(...args)=>cp.execFileSync('py',['teach-course/scripts/home.py',...args],{encoding:'utf8',env:{...process.env,TEACH_COURSE_HOME:dir}}).trim()
function put(id,data){let f=path.join(dir,'input.json');fs.writeFileSync(f,JSON.stringify(data));run('put',id,f)}
const sample={title:'机器学习',route:['导览','估算价格'],requires:{'高等数学':'曲线','线性代数':'矩阵'}}
put('ml',sample)
put('ml',{done:[sample.route[0]],weak:['不清楚为什么要平方'],resume:'接着算',mastery:{[sample.route[0]]:'已理解'}})
put('net',{title:'计算机网络',route:['第一步'],requires:{'高等数学':'测试','数据结构':'测试'}})
const url=run('open','ml','--link')
;(async()=>{
const b=await chromium.launch({channel:'msedge',headless:true})
try{
const page=await b.newPage({viewport:{width:1200,height:900}})
page.setDefaultTimeout(4500)
await page.goto(url)
const math=page.getByLabel('高等数学')
await math.selectOption('学过但忘了')
await page.click('button')
await page.getByText(/已保存，回到/).waitFor()
await page.selectOption('#course','net')
await page.getByLabel('数据结构').waitFor()
assert.equal(await math.inputValue(),'学过但忘了')
assert.equal(await page.getByLabel('线性代数').count(),0)
assert.equal(await page.locator('#count').textContent(),'已完成 0 / 1 章')
assert(!((await page.locator('#weak').textContent()).includes('平方')))
await math.selectOption('高')
await page.click('button')
await page.getByText(/已保存，回到/).waitFor()
await page.reload()
await math.waitFor()
assert.equal(await math.inputValue(),'高')
assert((await page.locator('#weak').textContent()).includes('平方'))
assert.equal(JSON.parse(run('show','ml')).resume,'接着算')
await page.setViewportSize({width:375,height:812})
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
console.log('PASS shared levels, separate route/progress/weak/resume, reload and mobile width')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
