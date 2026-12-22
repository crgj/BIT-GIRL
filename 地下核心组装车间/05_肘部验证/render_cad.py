"""Render original CAD geometry with VTK (offscreen)."""
import vtk, math
from elbow import parts,data,loc
def render(spread=False):
    view=vtk.vtkRenderer()
    window=vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetSize(1800,1100)
    window.SetMultiSamples(8)
    window.AddRenderer(view)
    view.SetBackground(0.951,0.965,0.970)
    for name,part in parts.items():
        color,dz=data[name]
        sh=loc(part,0,0,dz if spread else 0).val()
        geo=sh.toVtkPolyData(tolerance=0.03,angularTolerance=0.08,normals=True)
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(geo)
        actor=vtk.vtkActor(); actor.SetMapper(mapper)
        pr=actor.GetProperty()
        pr.SetColor(*[int(color[i:i+2],16)/255 for i in (1,3,5)])
        pr.SetInterpolationToPhong();pr.SetAmbient(.24);pr.SetDiffuse(.79);pr.SetSpecular(.28);pr.SetSpecularPower(28)
        view.AddActor(actor)
    cam=view.GetActiveCamera()
    cam.SetPosition(150,-335,290 if spread else 480); cam.SetFocalPoint(0,23,0)
    cam.SetViewUp(0,1,0)
    cam.ParallelProjectionOn()
    view.ResetCamera()
    kit=vtk.vtkLightKit();kit.SetKeyLightIntensity(.85);kit.AddLightsToRenderer(view)
    # Tight orthographic frame from the projected CAD vertices.
    window.Render()
    xs=[];ys=[]
    for name,part in parts.items():
        for v in part.val().Vertices():
            x,y,z=v.toTuple()
            view.SetWorldPoint(x,y,z+(data[name][1] if spread else 0),1)
            view.WorldToDisplay();a,b,_=view.GetDisplayPoint();xs.append(a);ys.append(b)
    view.SetDisplayPoint((max(xs)+min(xs))/2,(max(ys)+min(ys))/2,0.5);view.DisplayToWorld()
    x,y,z,w=view.GetWorldPoint(); old=cam.GetFocalPoint()
    shift=[q/w-o for q,o in zip([x,y,z],old)]
    cam.SetFocalPoint(*[p+d for p,d in zip(cam.GetFocalPoint(),shift)])
    cam.SetPosition(*[p+d for p,d in zip(cam.GetPosition(),shift)])
    cam.SetParallelScale(cam.GetParallelScale()*max((max(xs)-min(xs))/1800,(max(ys)-min(ys))/1100)*1.12)
    view.ResetCameraClippingRange()
    window.Render()
    img=vtk.vtkWindowToImageFilter(); img.SetInput(window);img.ReadFrontBufferOff();img.Update()
    file=vtk.vtkPNGWriter();file.SetInputConnection(img.GetOutputPort());file.SetFileName('CAD_exploded.png' if spread else 'CAD_45.png');file.Write()
    window.Finalize()
if __name__=='__main__':
    render();render(True)
