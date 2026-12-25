/* Deterministic calculations; no network, storage or pricing feeds. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.AcademyDecision=api})(typeof globalThis==='undefined'?this:globalThis,function(){
  'use strict';
  function number(v,label,{min=0,max=1e12,integer=false}={}){
    if(v===null||typeof v==='boolean'||(typeof v==='string'&&!v.trim()))throw Error(label);
    const n=Number(v); if(!Number.isFinite(n)||n<min||n>max||(integer&&!Number.isInteger(n)))throw Error(label);return n;
  }
  function roi(input){
    const tasks=number(input.tasks,'تعداد وظایف',{integer:true}),baseline=number(input.baseline,'زمان فعلی',{max:1440}),after=number(input.after,'زمان پس از تغییر',{max:1440}),hourly=number(input.hourly,'ارزش یک ساعت'),unit=number(input.unit,'هزینه هر وظیفه'),fixed=number(input.fixed,'هزینه ماهانه');
    const savedHours=tasks*(baseline-after)/60,value=savedHours*hourly,cost=tasks*unit+fixed,net=value-cost;
    return {savedHours,value,cost,net,roiPercent:cost>0?net/cost*100:null,breakEvenTasks:(baseline-after)/60*hourly-unit>0?Math.ceil(fixed/((baseline-after)/60*hourly-unit)):null};
  }
  function studyPlan(registry,role,hours){
    const h=number(hours,'ساعت هفتگی',{min:1,max:20,integer:true});
    const byId=new Map(registry.data.map(r=>[r.id,r]));
    const items=role==='ml'?registry.appliedML.road.map(s=>({id:s.id,title:s.title,refs:s.refs,task:s.deliverable,hours:s.hours,modules:s.modules})):role==='creative'?registry.creativeStudio.road.map(s=>({id:s.id,title:s.title,refs:s.refs,task:s.deliverable,hours:s.hours,modules:s.modules})):role==='pm'?registry.pmRoadmap.map(s=>({id:s.id,title:s.title,refs:s.refs,task:s.artifact,hours:3})):role==='manager'||role==='engineer'?registry.plan.map(s=>({id:'week-'+s.week,title:s.title,refs:role==='manager'?s.mrefs:s.erefs,task:s.deliverable,hours:s.study})):null;
    if(!items) throw Error('نقش');
    const eligible=r=>r&&r.verified&&['رایگان تأییدشده','محتوای عمومی'].includes(r.access)&&r.type!=='الگوی طراحی دوره';
    return items.map(x=>{const refs=x.refs.map(id=>byId.get(id)).filter(Boolean);const core=refs.filter(eligible).slice(0,h<=2?1:2);const ext=registry.learningExtensions;const extra=role==='pm'||role==='creative'||role==='ml'?null:ext?.road?.find(w=>'week-'+w.week===x.id);const modules=role==='creative'||role==='ml'?x.modules:role==='pm'?ext?.pmOptional?.[x.id]||[]:extra?.modules||[];const supplementRefs=extra?.refs||modules.flatMap(id=>registry.atlas.find(m=>m.id===id)?.refs||[]);const optional=[...new Set([...refs.filter(r=>!core.includes(r)).map(r=>r.id),...supplementRefs])].filter(id=>byId.has(id)&&!core.some(r=>r.id===id));return {...x,core:core.map(r=>r.id),optional,modules,supplement:extra?{minutes:extra.optionalMinutes,exercise:role==='manager'?extra.manager:extra.engineer,deliverable:extra.deliverable}:null,weeks:Math.max(1,Math.ceil(x.hours/h))}});
  }
  return Object.freeze({roi,studyPlan,number});
});
