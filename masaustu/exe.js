// electron.exe'ye simge ve ad yazar: node exe.js <giriş.exe> <simge.ico> <çıktı.exe>   (npm i resedit)
const fs=require('fs');(async()=>{const R=await import(require.resolve('resedit',{paths:[process.cwd()]}));const [,,g,i,c]=process.argv,L=R.default?.NtExecutable?R.default:R;
const exe=L.NtExecutable.from(fs.readFileSync(g)),res=L.NtExecutableResource.from(exe),ic=L.Data.IconFile.from(fs.readFileSync(i));
const gr=L.Resource.IconGroupEntry.fromEntries(res.entries);L.Resource.IconGroupEntry.replaceIconsForResource(res.entries,gr[0].id,gr[0].lang,ic.icons.map(q=>q.data));
const v=L.Resource.VersionInfo.fromEntries(res.entries)[0],l=v.getAllLanguagesForStringValues()[0];v.setFileVersion(1,0,0,0,l.lang);v.setProductVersion(1,0,0,0,l.lang);v.setStringValues(l,{ProductName:'Çamur Yolu',FileDescription:'Çamur Yolu',CompanyName:'Çamur Yolu',LegalCopyright:'',InternalName:'CamurYolu',OriginalFilename:'CamurYolu.exe'});v.outputToResourceEntries(res.entries);
res.outputResource(exe);fs.writeFileSync(c,Buffer.from(exe.generate()))})();
