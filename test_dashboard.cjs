// Execute the bundled dashboard with minimal in-memory controls, without a browser.
const fs=require('fs'),vm=require('vm'),assert=require('assert')
const code=fs.readFileSync(__dirname+'/output/Skechers.html','utf8').split('<script>')[1].split('</script>')[0]
const nodes={},document={getElementById:k=>nodes[k]??={},querySelectorAll:()=>Array.from({length:6},()=>({}))}
vm.runInNewContext(code+`
assert.equal(Object.keys(cases).length,729)
for(const [k,r] of Object.entries(cases)){
 setCase(k)
 assert(nodes.heat.innerHTML.includes("pick"))
 assert(!nodes.metrics.innerHTML.includes("NaN"))
 assert(nodes.metrics.innerHTML.includes(r.gap?'Funding shortfall':f(r.irr,2)+'%'))
}
setCase("111111")
assert(nodes.metrics.innerHTML.includes("15.71%"))
`,{document,assert,nodes},{timeout:30000})
console.log('729 dashboard states passed.')
