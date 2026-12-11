import pathlib,hashlib,json
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
T=pathlib.Path('_base/T.html').read_text();sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(T)=='67883a4d5fdffea9ac48380e75a0acd24aeda9cad6edea91dc3262298bcc63aa'
a='<div style="position:absolute;bottom:4px;left:4px;font-size:10px;color:#aaa;pointer-events:none">Crow recording:'
b='<div id="credit" style="position:absolute;bottom:4px;left:4px;font-size:10px;color:#aaa;pointer-events:none">Crow recording:'
assert T.count(a)==1;U=T.replace(a,b,1)
css="""#mobile-stage #credit{max-width:calc(65% - 8px);overflow-wrap:anywhere;line-height:1.2}
#mobile-stage.portrait-stage #credit{max-width:calc(100% - 8px)}
#mobile-stage.portrait-stage #hint{bottom:44px;right:8px;max-width:45%}
"""
assert U.count('</style><div id="mobile-stage">')==1
U=U.replace('</style><div id="mobile-stage">',css+'</style><div id="mobile-stage">',1)
assert U.replace(css,'',1).replace(b,a,1)==T
(E/'T.html').write_text(T);(E/'U.html').write_text(U)
(E/'mobile-final-build.json').write_text(json.dumps({'T':sha(T),'U':sha(U),'reversible':True,'scope':'only observed portrait attribution/operation-hint overlap CSS; preserve all touch code and gameplay'},indent=2))
