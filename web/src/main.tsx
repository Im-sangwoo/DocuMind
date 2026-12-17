import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
type Doc={ocr_pages?:number[],key:string,pages:number,chunks:number,generation:boolean,name:string}
type Result={hits:{page:number,text:string,score:number}[],answer?:string,ms:number,weak:boolean}
async function api(url:string,options:RequestInit={}){
 const res=await fetch('/api/'+url,{method:'POST',...options})
 const data=await res.json()
 if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'입력 내용을 확인해 주세요.')
 return data
}
function App(){
 const [doc,setDoc]=useState<Doc>(),[q,setQ]=useState(''),[result,setResult]=useState<Result>()
 const [busy,setBusy]=useState(''),[error,setError]=useState(''),[ai,setAi]=useState(false)
 async function run(message:string,fn:()=>Promise<void>){
  setError('');setBusy(message)
  try{await fn()}catch(e){setError(e instanceof Error?e.message:'서버 연결을 확인하세요.')}finally{setBusy('')}
 }
 function openDoc(file?:File){
  run('문서를 읽고 있어요. 스캔본은 문자 인식에 시간이 걸립니다.',async()=>{
   const data=new FormData()
   if(file)data.append('file',file)
   const response=file?await api('document',{body:data}):await api('demo')
   setDoc({...response,name:file?.name||'팀 자료실 이용 안내'});setResult(undefined);setAi(false);setQ(file?'':'책을 며칠 동안 빌릴 수 있나요?')
  })
 }
 return <><header><b><i>◫</i> DocuMind</b><small>●　LOCAL CPU</small></header>
 <main><aside><h3>내 문서</h3>
 <input type="file" id="file" accept=".pdf,.png,.jpg,.jpeg" disabled={!!busy} onChange={e=>{const f=e.target.files?.[0];if(f)openDoc(f);e.target.value=''}}/>
 <label className="upload" htmlFor="file"><strong>＋</strong>PDF 또는 이미지 선택<span>PDF · PNG · JPG | 최대 10MB</span></label>
 <button className="example" disabled={!!busy} onClick={()=>openDoc()}>예제 문서 열기　↗</button>
 {doc&&<div className="doc">{doc.name}<span>{doc.pages}쪽 · {doc.chunks}개 구간</span>{!!doc.ocr_pages?.length && <span>OCR 적용 {doc.ocr_pages.length}쪽 · 원본과 대조해 주세요.</span>}
 <button disabled={!!busy} onClick={()=>run('삭제 중…',async()=>{await api('document/'+doc.key,{method:'DELETE'});setDoc(undefined);setResult(undefined);setQ('');setAi(false)})}>문서 닫기</button></div>}
 <p>한 번에 문서 한 개를 검색합니다. 다른 문서를 열면 이전 검색 색인은 메모리에서 삭제됩니다.</p></aside>
 <section><div className="kicker">SEMANTIC SEARCH</div><h1>문서에서 근거를 찾아보세요.</h1>
 <p>질문과 의미가 가까운 원문과 페이지를 보여줍니다.</p>
 <form onSubmit={e=>{e.preventDefault();if(doc&&q.trim())run('검색 중…',async()=>{setResult(await api('search',{headers:{'Content-Type':'application/json'},body:JSON.stringify({key:doc.key,question:q,generate:ai})}))})}}>
 <input aria-label="질문" maxLength={300} placeholder={doc?'문서에 대해 질문하세요':'문서나 이미지를 열어주세요'} value={q} disabled={!doc||!!busy} onChange={e=>{setQ(e.target.value);setResult(undefined)}}/><button disabled={!doc||!!busy||!q.trim()}>검색 ↑</button></form>
 {doc?.generation&&<label><input type="checkbox" checked={ai} disabled={!!busy} onChange={e=>{setAi(e.target.checked);setResult(undefined)}}/> 질문과 검색된 원문을 Google Gemini로 보내 답변 생성</label>}
 <p role="status">{busy||error}</p>
 {result&&<>{result.weak&&<p>관련성이 낮습니다. 문서에 답이 없을 수 있어요.</p>}{result.answer&&<article>{result.answer}</article>}
 <h3>관련 원문 <small>{result.ms} ms</small></h3>{result.hits.map((h,i)=><article key={i}><b>{h.page}쪽</b><small>유사도 {h.score.toFixed(3)}</small><div>{h.text}</div></article>)}</>}
 </section></main></>
}
createRoot(document.getElementById('root')!).render(<App/>)
