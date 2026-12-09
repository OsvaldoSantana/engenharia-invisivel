"""Optional VTK preview of neutral procedural asset assemblies, not a benchmark.
Reads only the reconstructed trusted draft catalog. No network or paid effects.
"""
import argparse
from pathlib import Path
import platform
from .assets import build, verify
from .contracts import ROOT, check, load, repository_text_bytes
from .panel import write_new, fingerprint
from .render_benchmark import file_sha


def render_assembly(vtk, convert, Image, catalog, assembly):
    renderer=vtk.vtkRenderer();renderer.SetBackground(.047,.082,.125);renderer.SetBackground2(.09,.16,.22);renderer.GradientBackgroundOn()
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(760,630);win.SetMultiSamples(4);win.AddRenderer(renderer)
    try:
        for inst in assembly['instances']:
            mat=catalog['materials'][inst['material']]
            for g in inst['primitives']:
                if g['shape']=='box':
                    src=vtk.vtkCubeSource();src.SetXLength(g['size_m'][0]);src.SetYLength(g['size_m'][1]);src.SetZLength(g['size_m'][2])
                elif g['shape']=='cylinder':
                    src=vtk.vtkCylinderSource();src.SetRadius(g['radius_m']);src.SetHeight(g['length_m']);src.SetResolution(g['resolution'])
                elif g['shape']=='sphere':
                    src=vtk.vtkSphereSource();src.SetRadius(g['radius_m']);src.SetThetaResolution(g['resolution']);src.SetPhiResolution(g['resolution'])
                else:raise ValueError('unknown preview primitive')
                mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(src.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mapper);actor.SetPosition(*g['center_m'])
                if g['shape']=='cylinder':
                    if g['axis']=='z':actor.RotateX(90)
                    elif g['axis']=='x':actor.RotateZ(-90)
                    else:raise ValueError('unsupported axis')
                p=actor.GetProperty();p.SetColor(*mat['rgb']);p.SetOpacity(mat['opacity']);p.SetAmbient(.25);p.SetDiffuse(.75);p.SetSpecular(.30);p.SetSpecularPower(28);renderer.AddActor(actor)
        camera=renderer.GetActiveCamera();c=assembly['camera'];camera.SetPosition(*c['position_m']);camera.SetFocalPoint(*c['target_m']);camera.SetViewUp(0,0,1);camera.ParallelProjectionOn();camera.SetParallelScale(c['parallel_scale_m']);renderer.ResetCameraClippingRange()
        renderer.AutomaticLightCreationOff()
        t=c['target_m'];s=c['parallel_scale_m']
        for direction,intensity,color in [((3,-5,6),1,(.95,.97,1)),((-4,-2,5),.5,(.55,.80,1)),((2,4,4),.55,(1,.83,.61))]:
            light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*(t[i]+s*direction[i] for i in range(3)));light.SetFocalPoint(*t);light.SetIntensity(intensity);light.SetColor(*color);renderer.AddLight(light)
        win.Render();grab=vtk.vtkWindowToImageFilter();grab.SetInput(win);grab.SetInputBufferTypeToRGB();grab.ReadFrontBufferOff();grab.Update()
        data=convert(grab.GetOutput().GetPointData().GetScalars()).reshape(630,760,3)[::-1].copy()
        cap=win.ReportCapabilities();renderer_name=next((l.split(':',1)[-1].strip() for l in cap.splitlines() if 'OpenGL renderer string:' in l),'unknown')
        return Image.fromarray(data),renderer_name
    finally:win.Finalize()


def preview(directory):
    from .policy import authorize_effect
    authorize_effect(load(ROOT/'config/policy.json'),'local_validation')
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    from PIL import Image,ImageDraw,ImageFont
    from .vtk_bench_worker import _fonts
    report=verify(build());a=report['artifact'];out=Path(directory)
    check(out.parent.is_dir() and not out.exists(),'preview directory must be new');out.mkdir()
    fonts,font_hashes=_fonts(ImageFont)
    sheet=Image.new('RGB',(1600,2440),(11,21,32));draw=ImageDraw.Draw(sheet)
    def text(x,y,s,size=30,bold=False,color=(238,246,250)):
        draw.text((x,y),s,font=fonts[size,bold],fill=color)
    def fmt(v,places=2):return f'{v:,.{places}f}'.replace(',','_').replace('.',',').replace('_','.')
    text(42,30,'ENGENHARIA INVISÍVEL / EI-06.1a',44,True);text(42,100,'Biblioteca procedural · mesmos componentes, parâmetros diferentes',30,color=(160,184,199))
    text(42,148,'Seis prévias estáticas · modelos idealizados · revisão pendente',26,color=(88,214,222))
    names={'pressure':'01  Pressão hidrostática','lever':'02  Braço de alavanca','pistons':'03  Pistões hidráulicos'}
    rows=[];renderer_name=None
    for idx,sid in enumerate(names):
        y=205+idx*740;text(42,y,names[sid],34,True)
        ass=[x for x in a['assemblies'] if x['scene_id']==sid and x['frame'] in (0,89)]
        for j,assembly in enumerate(ass):
            x=40+j*780;im,r=render_assembly(vtk,vtk_to_numpy,Image,a['catalog'],assembly);check(renderer_name is None or renderer_name==r,'mixed renderer');renderer_name=r
            p=out/f'{sid}-{assembly["frame"]:02}.png';im.save(p);sheet.paste(im,(x,y+46))
            m=assembly['measurements'];label=({'pressure':lambda:f'h = {fmt(m["depth_m"])} m   |   p = {fmt(m["pressure_pa"]/1000)} kPa',
               'lever':lambda:f'r = {fmt(m["lever_arm_m"])} m   |   torque = {fmt(m["torque_nm"],1)} N·m',
               'pistons':lambda:f'F₂ = {fmt(m["force2_n"],0)} N   |   curso = {fmt(m["travel2_m"]*1000,1)} mm'})[sid]()
            text(x+16,y+681,label,30,True,color=(88,214,222))
            rows.append({'scene_id':sid,'frame':assembly['frame'],'assembly_sha256':assembly['assembly_sha256'],'filename':p.name,'sha256':file_sha(p),'width':760,'height':630})
    p=out/'contact.png';sheet.save(p)
    # Reopen and verify actual PNGs and sizes. No claim of semantic pixel validation.
    for r in rows:
        with Image.open(out/r['filename']) as im:
            check(im.format=='PNG' and im.size==(r['width'],r['height']),'preview image invalid');im.verify()
        check(file_sha(out/r['filename'])==r['sha256'],'preview hash changed')
    with Image.open(p) as im:check(im.size==(1600,2440),'contact dimensions changed');im.verify()
    evidence={'catalog_report_sha256':report['artifact_sha256'],'origin':'local_vtk_preview','python':platform.python_version(),
              'vtk':vtk.vtkVersion.GetVTKVersion(),'renderer':renderer_name,'font_sha256':font_hashes,
              'preview_code_sha256':__import__('hashlib').sha256(repository_text_bytes(Path(__file__))).hexdigest(),
              'images':rows,'contact_sha256':file_sha(p),'visual_review':'pending','production_authorized':False,'publication_authorized':False}
    write_new(out/'preview.json',dict(evidence,evidence_sha256=fingerprint(evidence)));print(evidence['contact_sha256'])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True);a=p.parse_args();preview(a.directory)

if __name__=='__main__':main()
