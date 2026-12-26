import {bundle} from "@remotion/bundler";
import {selectComposition,renderStill,openBrowser} from "@remotion/renderer";
import path from "path";
const [,,comp,dir,...fr]=process.argv;
const serveUrl=await bundle({entryPoint:path.resolve("src/index.tsx")});
const composition=await selectComposition({serveUrl,id:comp});
const b=await openBrowser("chrome");
for(const f of fr){await renderStill({composition,serveUrl,puppeteerInstance:b,frame:+f,output:`${dir}/${String(f).padStart(4,"0")}.jpeg`,imageFormat:"jpeg",scale:0.5,timeoutInMilliseconds:90000});console.log(f)}
await b.close({silent:true});process.exit(0);
