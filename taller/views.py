from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import localtime
import csv, json

from .models import Cliente, Dispositivo, OrdenTrabajo, Bitacora

def healthz(request):
    return JsonResponse({"status": "ok"})

@login_required
def panel(request):
    return render(request, 'panel.html', {
        "clientes": Cliente.objects.count(),
        "dispositivos": Dispositivo.objects.count(),
        "ordenes": OrdenTrabajo.objects.count(),
    })

class ClientesLista(LoginRequiredMixin, ListView):
    model = Cliente
    template_name = 'clientes_lista.html'
    context_object_name = 'clientes'
    paginate_by = 50

class ClienteCrear(LoginRequiredMixin, CreateView):
    model = Cliente
    fields = ['nombre','correo','telefono']
    success_url = reverse_lazy('clientes_lista')
    template_name = 'formulario.html'

class DispositivosLista(LoginRequiredMixin, ListView):
    model = Dispositivo
    template_name = 'dispositivos_lista.html'
    context_object_name = 'dispositivos'
    def get_queryset(self):
        return Dispositivo.objects.select_related('cliente').order_by('-id')[:100]

@login_required
def dispositivo_crear(request, cliente_id):
    cliente = get_object_or_404(Cliente, pk=cliente_id)
    if request.method == 'POST':
        disp = Dispositivo.objects.create(
            cliente=cliente,
            marca=request.POST['marca'],
            modelo=request.POST.get('modelo',''),
            serie=request.POST.get('serie',''),
        )
        return redirect('orden_crear', dispositivo_id=disp.id)
    return render(request, 'dispositivo_formulario.html', {'cliente': cliente})

class OrdenesLista(LoginRequiredMixin, ListView):
    model = OrdenTrabajo
    template_name = 'ordenes_lista.html'
    context_object_name = 'ordenes'
    def get_queryset(self):
        return OrdenTrabajo.objects.select_related('dispositivo','dispositivo__cliente').order_by('-creado_en')[:50]

@login_required
def orden_crear(request, dispositivo_id):
    disp = get_object_or_404(Dispositivo, pk=dispositivo_id)
    if request.method == 'POST':
        ot = OrdenTrabajo.objects.create(
            dispositivo=disp,
            abierta_por=request.user,
            problema=request.POST['problema'],
            diagnostico=request.POST.get('diagnostico',''),
            costo_estimado=request.POST.get('costo_estimado',0) or 0
        )
        Bitacora.objects.create(orden=ot, nota='Orden creada', creado_por=request.user)
        return redirect('orden_detalle', pk=ot.pk)
    return render(request, 'orden_formulario.html', {'dispositivo': disp})

@login_required
def orden_detalle(request, pk):
    ot = get_object_or_404(OrdenTrabajo, pk=pk)
    if request.method == 'POST' and 'nota' in request.POST:
        Bitacora.objects.create(orden=ot, nota=request.POST['nota'], creado_por=request.user)
    logs = Bitacora.objects.filter(orden=ot).order_by('-creado_en')
    return render(request, 'orden_detalle.html', {'ot': ot, 'logs': logs})

@login_required
def orden_cambiar_estado(request, pk):
    ot = get_object_or_404(OrdenTrabajo, pk=pk)
    nuevo = request.GET.get('a','P')
    if nuevo in dict(OrdenTrabajo.ESTADOS):
        ot.estado = nuevo
        if nuevo in ('E','D'):
            ot.cerrado_en = timezone.now()
        ot.save()
        Bitacora.objects.create(orden=ot, nota=f'Estado cambiado a {ot.get_estado_display()}', creado_por=request.user)
    return redirect('orden_detalle', pk=pk)

@login_required
def orden_imprimir(request, pk):
    ot = get_object_or_404(OrdenTrabajo, pk=pk)
    logs = Bitacora.objects.filter(orden=ot).order_by('creado_en')
    return render(request, 'orden_imprimir.html', {'ot': ot, 'logs': logs})

# ---- Exportar CSV ----
@login_required
def ordenes_exportar_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=ordenes.csv'
    w = csv.writer(response)
    w.writerow(['ID','Cliente','Equipo','Estado','Creado','Costo estimado','Costo final'])
    for ot in OrdenTrabajo.objects.select_related('dispositivo','dispositivo__cliente').order_by('-creado_en'):
        w.writerow([
            ot.id,
            ot.dispositivo.cliente.nombre,
            f"{ot.dispositivo.marca} {ot.dispositivo.modelo}",
            ot.get_estado_display(),
            localtime(ot.creado_en).strftime('%Y-%m-%d %H:%M'),
            float(ot.costo_estimado),
            float(ot.costo_final),
        ])
    return response

# ---- API mínima ----
@require_http_methods(["GET"])
def api_ordenes(request):
    data = []
    for ot in OrdenTrabajo.objects.select_related('dispositivo','dispositivo__cliente').order_by('-creado_en')[:100]:
        data.append({
            "id": ot.id,
            "estado": ot.get_estado_display(),
            "creado_en": ot.creado_en,
            "cliente": ot.dispositivo.cliente.nombre,
            "equipo": f"{ot.dispositivo.marca} {ot.dispositivo.modelo}",
        })
    return JsonResponse(data, safe=False)

@csrf_exempt
@require_http_methods(["GET","PUT"])
def api_orden_detalle(request, pk):
    ot = get_object_or_404(OrdenTrabajo, pk=pk)
    if request.method == 'PUT':
        try:
            body = json.loads(request.body.decode() or "{}")
        except json.JSONDecodeError:
            body = {}
        est = body.get('estado')
        if est and est in dict(OrdenTrabajo.ESTADOS):
            ot.estado = est
        if 'costo_final' in body:
            ot.costo_final = body.get('costo_final') or 0
        ot.save()
    return JsonResponse({
        "id": ot.id,
        "estado": ot.get_estado_display(),
        "costo_final": str(ot.costo_final),
        "equipo": str(ot.dispositivo),
        "cliente": ot.dispositivo.cliente.nombre,
        "creado_en": ot.creado_en,
        "cerrado_en": ot.cerrado_en,
    })
