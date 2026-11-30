#target photoshop
app.displayDialogs=DialogModes.NO;
var folder=File($.fileName).parent;
var d=app.documents.add(400,300,72,'PSD smoke test',NewDocumentMode.RGB,DocumentFill.WHITE);
var l=d.artLayers.add(); l.kind=LayerKind.TEXT; l.name='Editable text'; l.textItem.contents='Editable text'; l.textItem.position=[30,80]; l.textItem.size=24;
var f=new File(folder+'/smoke_test.psd'); var o=new PhotoshopSaveOptions(); o.layers=true; d.saveAs(f,o,true,Extension.LOWERCASE); d.close(SaveOptions.DONOTSAVECHANGES);
var v=app.open(f); if(v.artLayers[0].kind!=LayerKind.TEXT || v.artLayers[0].textItem.contents!='Editable text') throw Error('text verification failed'); v.close(SaveOptions.DONOTSAVECHANGES);
