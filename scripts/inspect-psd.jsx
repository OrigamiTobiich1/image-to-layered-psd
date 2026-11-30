#target photoshop
// Set PSD_PATH and REPORT_PATH before running; inspection only, not visual acceptance.
(function(){
 if(typeof PSD_PATH==='undefined'||typeof REPORT_PATH==='undefined') throw Error('Set PSD_PATH and REPORT_PATH');
 var d=app.open(new File(PSD_PATH)), rows=[];
 function visit(container,prefix){for(var i=0;i<container.layers.length;i++){var l=container.layers[i], n=prefix+l.name;if(l.typename==='LayerSet'){rows.push('GROUP\t'+n);visit(l,n+'/');}else rows.push('LAYER\t'+n+'\t'+l.kind+'\tvisible='+l.visible+'\tlocked='+l.allLocked);}}
 try{rows.push('CANVAS\t'+d.width.as('px')+'\t'+d.height.as('px')+'\t'+d.resolution);visit(d,'');var f=new File(REPORT_PATH);f.encoding='UTF-8';if(!f.open('w'))throw Error('Cannot write report');f.write(rows.join('\n'));f.close();}finally{d.close(SaveOptions.DONOTSAVECHANGES);}
})();
