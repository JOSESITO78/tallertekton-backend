from django.db import models
from django.contrib.auth.models import User

class Cliente(models.Model):
    nombre = models.CharField(max_length=120)
    correo = models.EmailField(blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.nombre

class Dispositivo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    marca = models.CharField(max_length=60)
    modelo = models.CharField(max_length=60, blank=True)
    serie = models.CharField(max_length=60, blank=True)
    def __str__(self):
        return f"{self.marca} {self.modelo} ({self.cliente})"

class OrdenTrabajo(models.Model):
    ESTADOS = [('R','RECIBIDA'),('P','EN_PROCESO'),('E','LISTA'),('D','ENTREGADA')]
    dispositivo = models.ForeignKey(Dispositivo, on_delete=models.CASCADE)
    abierta_por = models.ForeignKey(User, on_delete=models.PROTECT)
    estado = models.CharField(max_length=1, choices=ESTADOS, default='R')
    problema = models.TextField()
    diagnostico = models.TextField(blank=True)
    costo_estimado = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    costo_final = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    creado_en = models.DateTimeField(auto_now_add=True)
    cerrado_en = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return f"OT#{self.id} - {self.get_estado_display()}"

class Bitacora(models.Model):
    orden = models.ForeignKey(OrdenTrabajo, on_delete=models.CASCADE)
    nota = models.TextField()
    creado_por = models.ForeignKey(User, on_delete=models.PROTECT)
    creado_en = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Log OT#{self.orden_id}"
