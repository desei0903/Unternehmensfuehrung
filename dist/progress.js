(function(root){
'use strict';
const empty=()=>({version:1,passed:[],wrong:[],first:{},notes:{},podcastTime:0});
function clean(raw,count=10){let s=empty();if(!raw||raw.version!==1)return s;s.passed=[...new Set((Array.isArray(raw.passed)?raw.passed:[]).filter(n=>Number.isInteger(n)&&n>=0&&n<count))];s.wrong=[...new Set((Array.isArray(raw.wrong)?raw.wrong:[]).filter(k=>typeof k==='string'&&/^([0-9]):[0-2]$/.test(k)))];s.first=raw.first&&typeof raw.first==='object'&&!Array.isArray(raw.first)?Object.fromEntries(Object.entries(raw.first).filter(([k,v])=>/^([0-9]):[0-2]$/.test(k)&&typeof v==='boolean')):{};s.notes=raw.notes&&typeof raw.notes==='object'&&!Array.isArray(raw.notes)?Object.fromEntries(Object.entries(raw.notes).filter(([k,v])=>/^([0-9])$/.test(k)&&typeof v==='string')):{};s.podcastTime=Number.isFinite(raw.podcastTime)?Math.max(0,Math.min(1800,raw.podcastTime)):0;return s;}
function open(s,n){return n===0||s.passed.includes(n)||s.passed.includes(n-1)}
function next(s){for(let i=0;i<10;i++)if(!s.passed.includes(i))return i;return 9}
function answer(s,key,correct,review=false){if(!review&&!(key in s.first))s.first[key]=correct;if(!correct&&!s.wrong.includes(key))s.wrong.push(key);if(correct&&review)s.wrong=s.wrong.filter(k=>k!==key);return s}
function pass(s,n,results){if(results.length===3&&results.every(Boolean)&&open(s,n)&&!s.passed.includes(n))s.passed.push(n);return s}
const api={empty,clean,open,next,answer,pass};root.ProgressCore=api;if(typeof module==='object')module.exports=api;
})(typeof window==='object'?window:globalThis);
