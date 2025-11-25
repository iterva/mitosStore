from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal

# ============================================================================
# SISTEMA DE USUARIOS Y ROLES
# ============================================================================

class Usuario(AbstractUser):
    """
    Usuario extendido con campos personalizados
    """
    telefono = models.CharField(max_length=20, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    biografia = models.TextField(blank=True, null=True)
    es_vendedor_verificado = models.BooleanField(default=False)
    calificacion_promedio = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    total_ventas = models.IntegerField(default=0)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    ultima_conexion = models.DateTimeField(auto_now=True)
    
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='usuarios',
        related_query_name='usuario',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='usuarios',
        related_query_name='usuario',
    )
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
    
    def __str__(self):
        return self.username


class Rol(models.Model):
    """
    Roles del sistema: Admin, Vendedor, Comprador, Moderador
    """
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)
    permisos = models.JSONField(default=dict, blank=True)
    
    puede_vender = models.BooleanField(default=False)
    puede_moderar = models.BooleanField(default=False)
    puede_administrar = models.BooleanField(default=False)
    puede_ver_reportes = models.BooleanField(default=False)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
    
    def __str__(self):
        return self.nombre


class UsuarioRol(models.Model):
    """
    Relación muchos a muchos entre Usuario y Rol
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='roles')
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE, related_name='usuarios')
    fecha_asignacion = models.DateTimeField(auto_now_add=True)
    asignado_por = models.ForeignKey(
        Usuario, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='roles_asignados'
    )
    
    class Meta:
        verbose_name = 'Usuario-Rol'
        verbose_name_plural = 'Usuarios-Roles'
        unique_together = ('usuario', 'rol')
    
    def __str__(self):
        return f"{self.usuario.username} - {self.rol.nombre}"


# ============================================================================
# SISTEMA DE TCG Y CARTAS
# ============================================================================

class TCG(models.Model):
    """
    Juegos de cartas (Mitos y Leyendas, Magic, Pokemon, etc.)
    """
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    logo = models.ImageField(upload_to='tcg_logos/', blank=True, null=True)
    sitio_web = models.URLField(blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'TCG'
        verbose_name_plural = 'TCGs'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


class Formato(models.Model):
    """
    Formatos de juego (Ej: Standard, Legacy, Vintage, etc.)
    """
    id_externo = models.CharField(max_length=100, unique=True, help_text="ID de la API externa")
    tcg = models.ForeignKey(TCG, on_delete=models.CASCADE, related_name='formatos')
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Formato'
        verbose_name_plural = 'Formatos'
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.tcg.nombre})"


class Expansion(models.Model):
    """
    Expansiones o Sets de un TCG
    """
    id_externo = models.IntegerField(null=True, blank=True, help_text="ID de la API externa")
    slug = models.SlugField(max_length=200, blank=True)
    
    tcg = models.ForeignKey(TCG, on_delete=models.CASCADE, related_name='expansiones')
    nombre = models.CharField(max_length=200)
    codigo = models.CharField(max_length=20, blank=True)
    orden = models.IntegerField(default=0, help_text="Orden de publicación")
    
    fecha_lanzamiento = models.DateField(blank=True, null=True)
    logo = models.URLField(max_length=500, blank=True, null=True, help_text="URL del logo externo")
    logo_local = models.ImageField(upload_to='expansiones/', blank=True, null=True, help_text="Logo descargado localmente")
    
    descripcion = models.TextField(blank=True)
    total_cartas = models.IntegerField(default=0)
    
    # Cartas destacadas y disponibilidad
    cartas_destacadas = models.JSONField(default=list, blank=True, help_text="IDs de cartas destacadas")
    razas_disponibles = models.JSONField(default=list, blank=True)
    rarezas_disponibles = models.JSONField(default=list, blank=True)
    tipos_disponibles = models.JSONField(default=list, blank=True)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Expansión'
        verbose_name_plural = 'Expansiones'
        ordering = ['-orden', '-fecha_lanzamiento']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['id_externo']),
        ]
    
    def __str__(self):
        return f"{self.tcg.nombre} - {self.nombre}"


class Raza(models.Model):
    """
    Razas/Tipos de cartas (Dragón, Caballero, Guerrero, etc.)
    """
    id_externo = models.CharField(max_length=50, unique=True, help_text="ID de la API")
    
    tcg = models.ForeignKey(TCG, on_delete=models.CASCADE, related_name='razas')
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    icono = models.ImageField(upload_to='razas/', blank=True, null=True)
    color_hex = models.CharField(max_length=7, default='#000000')
    
    class Meta:
        verbose_name = 'Raza'
        verbose_name_plural = 'Razas'
        ordering = ['nombre']
        indexes = [
            models.Index(fields=['id_externo']),
        ]
    
    def __str__(self):
        return f"{self.tcg.nombre} - {self.nombre}"


class TipoCarta(models.Model):
    """
    Tipos de cartas (Aliado, Talismán, Arma, Tótem, Artefacto)
    """
    TIPO_CHOICES = [
        ('1', 'Aliado'),
        ('2', 'Talismán'),
        ('3', 'Arma'),
        ('4', 'Tótem'),
        ('5', 'Artefacto'),
    ]
    
    id_externo = models.CharField(max_length=50, unique=True, help_text="ID de la API")
    
    tcg = models.ForeignKey(TCG, on_delete=models.CASCADE, related_name='tipos_carta')
    nombre = models.CharField(max_length=100)
    codigo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    descripcion = models.TextField(blank=True)
    color_hex = models.CharField(max_length=7, default='#000000')
    icono = models.ImageField(upload_to='tipos_carta/', blank=True, null=True)
    orden = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Tipo de Carta'
        verbose_name_plural = 'Tipos de Carta'
        ordering = ['orden', 'nombre']
        indexes = [
            models.Index(fields=['id_externo']),
        ]
    
    def __str__(self):
        return f"{self.tcg.nombre} - {self.nombre}"


class Carta(models.Model):
    """
    Cartas del TCG - Adaptado a la estructura de Mitos y Leyendas
    """
    # ========== IDENTIFICADORES ==========
    id_externo = models.IntegerField(unique=True, help_text="ID de la API externa")
    slug = models.SlugField(max_length=200, db_index=True)
    
    # ========== RELACIONES ==========
    tcg = models.ForeignKey(TCG, on_delete=models.CASCADE, related_name='cartas')
    expansion = models.ForeignKey(
        Expansion, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='cartas'
    )
    tipo_carta = models.ForeignKey(
        TipoCarta, 
        on_delete=models.PROTECT, 
        related_name='cartas',
        help_text="Tipo de carta (Aliado, Talismán, Arma, etc.)"
    )
    raza = models.ForeignKey(
        Raza, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='cartas'
    )
    
    # ========== INFORMACIÓN BÁSICA ==========
    nombre = models.CharField(max_length=200, db_index=True)
    numero_carta = models.CharField(max_length=50, blank=True, help_text="Número dentro de la edición (edid)")
    
    # ========== TEXTOS ==========
    habilidad = models.TextField(
        blank=True,  # ✅ Permite vacío en formularios
        null=True,   # ✅ Permite NULL en BD
        help_text="Descripción de las habilidades de la carta"
    )
    texto_sabor = models.TextField(blank=True, help_text="Texto de sabor (flavour)")
    
    # ========== ESTADÍSTICAS MITOS ==========
    costo = models.IntegerField(default=0, help_text="Costo en oro de la carta")
    fuerza = models.IntegerField(null=True, blank=True, help_text="Fuerza/Daño de la carta")
    
    # ========== RAREZA ==========
    rareza = models.CharField(
        max_length=50,
        blank=True,
        help_text="Nombre de la rareza de la carta"
    )
    
    # ========== IMÁGENES ==========
    url_imagen = models.URLField(max_length=500, blank=True, help_text="URL de la imagen de la carta")
    imagen_local = models.ImageField(
        upload_to='cartas/%Y/%m/',
        blank=True,
        null=True,
        help_text="Imagen descargada localmente"
    )
    
    # ========== ETIQUETAS Y FORMATOS ==========
    tags = models.JSONField(default=list, blank=True, help_text="Etiquetas de la carta")
    formatos = models.JSONField(default=list, blank=True, help_text="IDs de formatos donde es legal")
    
    # ========== COMPATIBILIDAD CON OTROS TCGs ==========
    atributos_extra = models.JSONField(
        default=dict, 
        blank=True,
        help_text="Atributos específicos del TCG (para futura expansión a otros juegos)"
    )
    
    # ========== FECHAS Y METADATA ==========
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Carta'
        verbose_name_plural = 'Cartas'
        ordering = ['nombre']
        indexes = [
            models.Index(fields=['nombre']),
            models.Index(fields=['slug']),
            models.Index(fields=['id_externo']),
            models.Index(fields=['tcg', 'expansion']),
            models.Index(fields=['costo']),
        ]
        unique_together = [('tcg', 'id_externo')]
    
    def __str__(self):
        return f"{self.nombre} ({self.expansion.nombre if self.expansion else 'Sin edición'})"
    
    def get_imagen_url(self):
        """Retorna la URL de la imagen (local o externa)"""
        if self.imagen_local:
            return self.imagen_local.url
        return self.url_imagen or None
    
    def es_mitos(self):
        """Retorna True si la carta es de Mitos y Leyendas"""
        return self.tcg.nombre.lower() in ['mitos y leyendas', 'mitos']


# ============================================================================
# SISTEMA DE INVENTARIO Y CONDICIONES
# ============================================================================

class CondicionCarta(models.Model):
    """
    Estado físico de la carta
    """
    CONDICION_CHOICES = [
        ('MINT', 'Mint (M)'),
        ('NEAR_MINT', 'Near Mint (NM)'),
        ('EXCELLENT', 'Excellent (EX)'),
        ('GOOD', 'Good (GD)'),
        ('LIGHT_PLAYED', 'Light Played (LP)'),
        ('PLAYED', 'Played (PL)'),
        ('POOR', 'Poor (P)'),
    ]
    
    codigo = models.CharField(max_length=20, choices=CONDICION_CHOICES, unique=True)
    nombre = models.CharField(max_length=50)
    descripcion = models.TextField()
    porcentaje_valor = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=100.00,
        help_text="Porcentaje del valor base (100 = precio completo)"
    )
    
    class Meta:
        verbose_name = 'Condición de Carta'
        verbose_name_plural = 'Condiciones de Carta'
        ordering = ['-porcentaje_valor']
    
    def __str__(self):
        return self.nombre


class IdiomaImpresion(models.Model):
    """
    Idioma de impresión de la carta
    """
    codigo = models.CharField(max_length=5, unique=True)
    nombre = models.CharField(max_length=50)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Idioma de Impresión'
        verbose_name_plural = 'Idiomas de Impresión'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


# ============================================================================
# SISTEMA DE COLECCIONES Y CARPETAS
# ============================================================================

class Carpeta(models.Model):
    """
    Carpetas/Colecciones de usuarios
    """
    TIPO_CHOICES = [
        ('COLECCION', 'Colección Personal'),
        ('VENTA', 'En Venta'),
        ('WISHLIST', 'Lista de Deseos'),
        ('INTERCAMBIO', 'Para Intercambio'),
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='carpetas')
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='COLECCION')
    es_publica = models.BooleanField(default=False)
    icono = models.ImageField(upload_to='carpetas/', blank=True, null=True)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Carpeta'
        verbose_name_plural = 'Carpetas'
        ordering = ['-fecha_actualizacion']
        unique_together = ('usuario', 'nombre')
    
    def __str__(self):
        return f"{self.usuario.username} - {self.nombre}"
    
    def total_cartas(self):
        return self.cartas.aggregate(total=models.Sum('cantidad'))['total'] or 0


class CartaEnCarpeta(models.Model):
    """
    Relación muchos a muchos entre Carpeta y Carta con datos adicionales
    """
    carpeta = models.ForeignKey(Carpeta, on_delete=models.CASCADE, related_name='cartas')
    carta = models.ForeignKey(Carta, on_delete=models.CASCADE, related_name='en_carpetas')
    
    cantidad = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    condicion = models.ForeignKey(
        CondicionCarta, 
        on_delete=models.PROTECT, 
        related_name='cartas_carpeta'
    )
    idioma = models.ForeignKey(
        IdiomaImpresion, 
        on_delete=models.PROTECT, 
        related_name='cartas_carpeta'
    )
    
    notas = models.TextField(blank=True)
    fecha_agregada = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Carta en Carpeta'
        verbose_name_plural = 'Cartas en Carpetas'
        unique_together = ('carpeta', 'carta', 'condicion', 'idioma')
    
    def __str__(self):
        return f"{self.carpeta.nombre} - {self.carta.nombre} x{self.cantidad}"


# ============================================================================
# SISTEMA DE VENTAS Y MARKETPLACE
# ============================================================================

class Publicacion(models.Model):
    """
    Cartas publicadas para venta
    """
    ESTADO_CHOICES = [
        ('ACTIVA', 'Activa'),
        ('PAUSADA', 'Pausada'),
        ('VENDIDA', 'Vendida'),
        ('CANCELADA', 'Cancelada'),
    ]
    
    vendedor = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='publicaciones')
    carta = models.ForeignKey(Carta, on_delete=models.CASCADE, related_name='publicaciones')
    condicion = models.ForeignKey(CondicionCarta, on_delete=models.PROTECT)
    idioma = models.ForeignKey(IdiomaImpresion, on_delete=models.PROTECT)
    
    cantidad_disponible = models.IntegerField(validators=[MinValueValidator(0)])
    precio_unitario = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    
    descripcion = models.TextField(blank=True)
    fotos_adicionales = models.JSONField(default=list, blank=True)
    
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='ACTIVA')
    destacada = models.BooleanField(default=False)
    
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    total_vistas = models.IntegerField(default=0)
    total_favoritos = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Publicación'
        verbose_name_plural = 'Publicaciones'
        ordering = ['-fecha_publicacion']
        indexes = [
            models.Index(fields=['estado', '-fecha_publicacion']),
            models.Index(fields=['vendedor', 'estado']),
        ]
    
    def __str__(self):
        return f"{self.carta.nombre} - ${self.precio_unitario} ({self.vendedor.username})"


class CarritoCompra(models.Model):
    """
    Carrito de compras
    """
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='carrito')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Carrito de Compra'
        verbose_name_plural = 'Carritos de Compra'
    
    def __str__(self):
        return f"Carrito de {self.usuario.username}"
    
    def total(self):
        total_items = sum(item.subtotal() for item in self.items.all())
        total_carpetas = sum(item.subtotal() for item in self.items_carpeta.all())
        return total_items + total_carpetas


class ItemCarrito(models.Model):
    """
    Items del carrito
    """
    carrito = models.ForeignKey(CarritoCompra, on_delete=models.CASCADE, related_name='items')
    publicacion = models.ForeignKey(Publicacion, on_delete=models.CASCADE)
    cantidad = models.IntegerField(validators=[MinValueValidator(1)])
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Item de Carrito'
        verbose_name_plural = 'Items de Carrito'
        unique_together = ('carrito', 'publicacion')
    
    def subtotal(self):
        return self.publicacion.precio_unitario * self.cantidad
    
    def __str__(self):
        return f"{self.publicacion.carta.nombre} x{self.cantidad}"


class Transaccion(models.Model):
    """
    Historial de transacciones
    """
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADA', 'Pagada'),
        ('ENVIADA', 'Enviada'),
        ('ENTREGADA', 'Entregada'),
        ('CANCELADA', 'Cancelada'),
        ('REEMBOLSADA', 'Reembolsada'),
    ]
    
    codigo_transaccion = models.CharField(max_length=50, unique=True, editable=False)
    
    comprador = models.ForeignKey(
        Usuario, 
        on_delete=models.PROTECT, 
        related_name='compras'
    )
    vendedor = models.ForeignKey(
        Usuario, 
        on_delete=models.PROTECT, 
        related_name='ventas'
    )
    
    total = models.DecimalField(max_digits=10, decimal_places=2)
    comision_plataforma = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    metodo_pago = models.CharField(max_length=50)
    
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    
    direccion_envio = models.JSONField(default=dict)
    numero_seguimiento = models.CharField(max_length=100, blank=True)
    
    fecha_transaccion = models.DateTimeField(auto_now_add=True)
    fecha_pago = models.DateTimeField(null=True, blank=True)
    fecha_envio = models.DateTimeField(null=True, blank=True)
    fecha_entrega = models.DateTimeField(null=True, blank=True)
    
    notas = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Transacción'
        verbose_name_plural = 'Transacciones'
        ordering = ['-fecha_transaccion']
        indexes = [
            models.Index(fields=['codigo_transaccion']),
            models.Index(fields=['comprador', '-fecha_transaccion']),
            models.Index(fields=['vendedor', '-fecha_transaccion']),
        ]
    
    def __str__(self):
        return f"Transacción {self.codigo_transaccion}"
    
    def save(self, *args, **kwargs):
        if not self.codigo_transaccion:
            import uuid
            self.codigo_transaccion = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)


class ItemTransaccion(models.Model):
    """
    Items de una transacción
    """
    transaccion = models.ForeignKey(
        Transaccion, 
        on_delete=models.CASCADE, 
        related_name='items'
    )
    publicacion = models.ForeignKey(Publicacion, on_delete=models.PROTECT)
    cantidad = models.IntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = 'Item de Transacción'
        verbose_name_plural = 'Items de Transacción'
    
    def subtotal(self):
        return self.precio_unitario * self.cantidad
    
    def __str__(self):
        return f"{self.publicacion.carta.nombre} x{self.cantidad}"


# ============================================================================
# SISTEMA DE VALORACIONES Y RESEÑAS
# ============================================================================

class Valoracion(models.Model):
    """
    Sistema de reputación entre usuarios
    """
    transaccion = models.OneToOneField(
        Transaccion, 
        on_delete=models.CASCADE, 
        related_name='valoracion'
    )
    evaluador = models.ForeignKey(
        Usuario, 
        on_delete=models.CASCADE, 
        related_name='valoraciones_dadas'
    )
    evaluado = models.ForeignKey(
        Usuario, 
        on_delete=models.CASCADE, 
        related_name='valoraciones_recibidas'
    )
    
    puntuacion = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField(blank=True)
    
    comunicacion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    rapidez_envio = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    estado_producto = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    
    fecha_valoracion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Valoración'
        verbose_name_plural = 'Valoraciones'
        ordering = ['-fecha_valoracion']
    
    def __str__(self):
        return f"{self.evaluador.username} valoró a {self.evaluado.username}: {self.puntuacion}★"


# ============================================================================
# SISTEMA DE WISHLIST Y FAVORITOS
# ============================================================================

class Wishlist(models.Model):
    """
    Lista de deseos de cartas
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='wishlist')
    carta = models.ForeignKey(Carta, on_delete=models.CASCADE, related_name='en_wishlists')
    
    precio_maximo = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="Precio máximo que el usuario está dispuesto a pagar"
    )
    condicion_minima = models.ForeignKey(
        CondicionCarta,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    notificar_disponibilidad = models.BooleanField(default=True)
    fecha_agregada = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Wishlist'
        verbose_name_plural = 'Wishlists'
        unique_together = ('usuario', 'carta')
        ordering = ['-fecha_agregada']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.carta.nombre}"


class FavoritoPublicacion(models.Model):
    """
    Publicaciones favoritas de usuarios
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='favoritos_publicacion')
    publicacion = models.ForeignKey(
        Publicacion, 
        on_delete=models.CASCADE, 
        related_name='usuarios_favoritos'
    )
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Favorito Publicación'
        verbose_name_plural = 'Favoritos Publicaciones'
        unique_together = ('usuario', 'publicacion')
        ordering = ['-fecha_agregado']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.publicacion.carta.nombre}"


# ============================================================================
# SISTEMA DE MENSAJERÍA
# ============================================================================

class Conversacion(models.Model):
    """
    Conversaciones entre usuarios
    """
    participantes = models.ManyToManyField(Usuario, related_name='conversaciones')
    publicacion = models.ForeignKey(
        Publicacion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conversaciones'
    )
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_ultimo_mensaje = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Conversación'
        verbose_name_plural = 'Conversaciones'
        ordering = ['-fecha_ultimo_mensaje']
    
    def __str__(self):
        usuarios = ", ".join([u.username for u in self.participantes.all()[:2]])
        return f"Conversación: {usuarios}"


class Mensaje(models.Model):
    """
    Mensajes entre usuarios
    """
    conversacion = models.ForeignKey(
        Conversacion, 
        on_delete=models.CASCADE, 
        related_name='mensajes'
    )
    remitente = models.ForeignKey(
        Usuario, 
        on_delete=models.CASCADE, 
        related_name='mensajes_enviados'
    )
    
    contenido = models.TextField()
    leido = models.BooleanField(default=False)
    
    fecha_envio = models.DateTimeField(auto_now_add=True)
    fecha_lectura = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Mensaje'
        verbose_name_plural = 'Mensajes'
        ordering = ['fecha_envio']
    
    def __str__(self):
        return f"{self.remitente.username}: {self.contenido[:50]}"


# ============================================================================
# SISTEMA DE DIRECCIONES
# ============================================================================

class DireccionEnvio(models.Model):
    """
    Direcciones de envío de usuarios
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='direcciones')
    
    alias = models.CharField(max_length=100)
    nombre_completo = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20)
    
    calle = models.CharField(max_length=200)
    numero = models.CharField(max_length=20)
    departamento = models.CharField(max_length=50, blank=True)
    
    ciudad = models.CharField(max_length=100)
    estado_provincia = models.CharField(max_length=100)
    codigo_postal = models.CharField(max_length=20)
    pais = models.CharField(max_length=100)
    
    referencia = models.TextField(blank=True)
    
    es_predeterminada = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Dirección de Envío'
        verbose_name_plural = 'Direcciones de Envío'
        ordering = ['-es_predeterminada', '-fecha_creacion']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.alias}"
    
    def save(self, *args, **kwargs):
        if self.es_predeterminada:
            DireccionEnvio.objects.filter(
                usuario=self.usuario, 
                es_predeterminada=True
            ).exclude(pk=self.pk).update(es_predeterminada=False)
        super().save(*args, **kwargs)


# ============================================================================
# SISTEMA DE VENTAS DE CARPETAS COMPLETAS
# ============================================================================

class PublicacionCarpeta(models.Model):
    """
    Publicación de carpetas completas para venta
    """
    ESTADO_CHOICES = [
        ('ACTIVA', 'Activa'),
        ('PAUSADA', 'Pausada'),
        ('VENDIDA', 'Vendida'),
        ('CANCELADA', 'Cancelada'),
    ]
    
    TIPO_VENTA_CHOICES = [
        ('TODO_JUNTO', 'Solo venta completa'),
        ('DIVISIBLE', 'Permite venta de cartas individuales'),
    ]
    
    vendedor = models.ForeignKey(
        Usuario, 
        on_delete=models.CASCADE, 
        related_name='publicaciones_carpeta'
    )
    carpeta = models.ForeignKey(
        Carpeta, 
        on_delete=models.CASCADE, 
        related_name='publicaciones'
    )
    
    titulo = models.CharField(max_length=300)
    descripcion = models.TextField()
    
    precio_carpeta_completa = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Precio por la carpeta completa"
    )
    precio_individual_calculado = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=0,
        help_text="Suma de precios individuales de todas las cartas"
    )
    descuento_porcentaje = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text="Porcentaje de descuento vs precio individual"
    )
    
    tipo_venta = models.CharField(
        max_length=20, 
        choices=TIPO_VENTA_CHOICES, 
        default='TODO_JUNTO',
        help_text="Si se puede vender por partes o solo completa"
    )
    
    imagen_portada = models.ImageField(upload_to='carpetas_venta/', blank=True, null=True)
    fotos_adicionales = models.JSONField(
        default=list, 
        blank=True,
        help_text="URLs de fotos adicionales de la carpeta"
    )
    
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='ACTIVA')
    destacada = models.BooleanField(default=False)
    
    total_cartas = models.IntegerField(default=0, editable=False)
    peso_estimado_gramos = models.IntegerField(
        default=0,
        help_text="Peso estimado para calcular envío"
    )
    
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    total_vistas = models.IntegerField(default=0)
    total_favoritos = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Publicación de Carpeta'
        verbose_name_plural = 'Publicaciones de Carpetas'
        ordering = ['-fecha_publicacion']
        indexes = [
            models.Index(fields=['estado', '-fecha_publicacion']),
            models.Index(fields=['vendedor', 'estado']),
        ]
    
    def __str__(self):
        return f"{self.titulo} - ${self.precio_carpeta_completa} ({self.vendedor.username})"
    
    def calcular_descuento(self):
        if self.precio_individual_calculado > 0:
            ahorro = self.precio_individual_calculado - self.precio_carpeta_completa
            self.descuento_porcentaje = (ahorro / self.precio_individual_calculado) * 100
        return self.descuento_porcentaje
    
    def actualizar_totales(self):
        self.total_cartas = self.carpeta.total_cartas()
        total = Decimal('0.00')
        for carta_carpeta in self.carpeta.cartas.all():
            publicacion_ref = Publicacion.objects.filter(
                carta=carta_carpeta.carta,
                condicion=carta_carpeta.condicion,
                idioma=carta_carpeta.idioma,
                estado='ACTIVA'
            ).order_by('precio_unitario').first()
            
            if publicacion_ref:
                total += publicacion_ref.precio_unitario * carta_carpeta.cantidad
        
        self.precio_individual_calculado = total
        self.calcular_descuento()


class CartaCarpetaPublicacion(models.Model):
    """
    Detalle de cartas incluidas en la publicación de carpeta
    """
    publicacion_carpeta = models.ForeignKey(
        PublicacionCarpeta,
        on_delete=models.CASCADE,
        related_name='cartas_incluidas'
    )
    carta = models.ForeignKey(Carta, on_delete=models.PROTECT)
    condicion = models.ForeignKey(CondicionCarta, on_delete=models.PROTECT)
    idioma = models.ForeignKey(IdiomaImpresion, on_delete=models.PROTECT)
    
    cantidad = models.IntegerField(validators=[MinValueValidator(1)])
    precio_referencia_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio de referencia individual en el momento de publicación"
    )
    
    disponible_individual = models.BooleanField(default=True)
    precio_individual_venta = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Precio si se vende por separado (solo si tipo_venta es DIVISIBLE)"
    )
    
    notas = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Carta en Publicación de Carpeta'
        verbose_name_plural = 'Cartas en Publicaciones de Carpetas'
        ordering = ['carta__nombre']
    
    def __str__(self):
        return f"{self.carta.nombre} x{self.cantidad} - {self.publicacion_carpeta.titulo}"


class OfertaCarpeta(models.Model):
    """
    Ofertas sobre publicaciones de carpetas
    """
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('ACEPTADA', 'Aceptada'),
        ('RECHAZADA', 'Rechazada'),
        ('CANCELADA', 'Cancelada'),
        ('EXPIRADA', 'Expirada'),
    ]
    
    publicacion_carpeta = models.ForeignKey(
        PublicacionCarpeta,
        on_delete=models.CASCADE,
        related_name='ofertas'
    )
    comprador = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='ofertas_carpeta_realizadas'
    )
    
    monto_ofrecido = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    mensaje = models.TextField(
        blank=True,
        help_text="Mensaje opcional del comprador al hacer la oferta"
    )
    
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    respuesta_vendedor = models.TextField(blank=True)
    
    fecha_oferta = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField(
        help_text="Fecha límite para aceptar la oferta"
    )
    fecha_respuesta = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Oferta de Carpeta'
        verbose_name_plural = 'Ofertas de Carpetas'
        ordering = ['-fecha_oferta']
        indexes = [
            models.Index(fields=['publicacion_carpeta', 'estado']),
            models.Index(fields=['comprador', 'estado']),
        ]
    
    def __str__(self):
        return f"Oferta de {self.comprador.username} por ${self.monto_ofrecido} - {self.estado}"
    
    def save(self, *args, **kwargs):
        if not self.fecha_expiracion:
            from datetime import timedelta
            from django.utils import timezone
            self.fecha_expiracion = timezone.now() + timedelta(hours=48)
        super().save(*args, **kwargs)


class ItemCarritoCarpeta(models.Model):
    """
    Items de carpetas completas en el carrito
    """
    TIPO_COMPRA_CHOICES = [
        ('COMPLETA', 'Carpeta completa'),
        ('PARCIAL', 'Selección de cartas'),
    ]
    
    carrito = models.ForeignKey(
        CarritoCompra,
        on_delete=models.CASCADE,
        related_name='items_carpeta'
    )
    publicacion_carpeta = models.ForeignKey(
        PublicacionCarpeta,
        on_delete=models.CASCADE
    )
    
    tipo_compra = models.CharField(
        max_length=20,
        choices=TIPO_COMPRA_CHOICES,
        default='COMPLETA'
    )
    
    cartas_seleccionadas = models.ManyToManyField(
        CartaCarpetaPublicacion,
        blank=True,
        related_name='en_carritos'
    )
    
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Item de Carrito - Carpeta'
        verbose_name_plural = 'Items de Carrito - Carpetas'
        unique_together = ('carrito', 'publicacion_carpeta')
    
    def subtotal(self):
        if self.tipo_compra == 'COMPLETA':
            return self.publicacion_carpeta.precio_carpeta_completa
        else:
            total = Decimal('0.00')
            for carta in self.cartas_seleccionadas.all():
                if carta.precio_individual_venta:
                    total += carta.precio_individual_venta * carta.cantidad
            return total
    
    def __str__(self):
        tipo = "Completa" if self.tipo_compra == 'COMPLETA' else "Parcial"
        return f"{self.publicacion_carpeta.titulo} ({tipo})"


class ItemTransaccionCarpeta(models.Model):
    """
    Items de carpetas en una transacción
    """
    transaccion = models.ForeignKey(
        Transaccion,
        on_delete=models.CASCADE,
        related_name='items_carpeta'
    )
    publicacion_carpeta = models.ForeignKey(
        PublicacionCarpeta,
        on_delete=models.PROTECT
    )
    
    tipo_compra = models.CharField(max_length=20)
    precio_pagado = models.DecimalField(max_digits=10, decimal_places=2)
    
    cartas_compradas = models.JSONField(
        default=dict,
        help_text="Snapshot de las cartas incluidas en la compra"
    )
    
    class Meta:
        verbose_name = 'Item de Transacción - Carpeta'
        verbose_name_plural = 'Items de Transacción - Carpetas'
    
    def __str__(self):
        return f"{self.publicacion_carpeta.titulo} - ${self.precio_pagado}"


class FavoritoCarpeta(models.Model):
    """
    Carpetas publicadas favoritas de usuarios
    """
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='carpetas_favoritas'
    )
    publicacion_carpeta = models.ForeignKey(
        PublicacionCarpeta,
        on_delete=models.CASCADE,
        related_name='usuarios_favoritos_carpeta'
    )
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    notificar_cambio_precio = models.BooleanField(
        default=True,
        help_text="Notificar si baja el precio"
    )
    
    class Meta:
        verbose_name = 'Carpeta Favorita'
        verbose_name_plural = 'Carpetas Favoritas'
        unique_together = ('usuario', 'publicacion_carpeta')
        ordering = ['-fecha_agregado']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.publicacion_carpeta.titulo}"


class HistorialPrecioCarpeta(models.Model):
    """
    Historial de cambios de precio en publicaciones de carpetas
    """
    publicacion_carpeta = models.ForeignKey(
        PublicacionCarpeta,
        on_delete=models.CASCADE,
        related_name='historial_precios'
    )
    precio_anterior = models.DecimalField(max_digits=10, decimal_places=2)
    precio_nuevo = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_cambio = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Historial de Precio - Carpeta'
        verbose_name_plural = 'Historial de Precios - Carpetas'
        ordering = ['-fecha_cambio']
    
    def __str__(self):
        return f"{self.publicacion_carpeta.titulo}: ${self.precio_anterior} → ${self.precio_nuevo}"


class PaqueteEspecial(models.Model):
    """
    Paquetes especiales que agrupan múltiples carpetas o publicaciones
    """
    ESTADO_CHOICES = [
        ('ACTIVO', 'Activo'),
        ('PAUSADO', 'Pausado'),
        ('AGOTADO', 'Agotado'),
        ('CANCELADO', 'Cancelado'),
    ]
    
    vendedor = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='paquetes_especiales'
    )
    
    titulo = models.CharField(max_length=300)
    descripcion = models.TextField()
    imagen = models.ImageField(upload_to='paquetes/', blank=True, null=True)
    
    carpetas_incluidas = models.ManyToManyField(
        PublicacionCarpeta,
        related_name='en_paquetes',
        blank=True
    )
    publicaciones_incluidas = models.ManyToManyField(
        Publicacion,
        related_name='en_paquetes',
        blank=True
    )
    
    precio_paquete = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    precio_individual_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    
    stock_disponible = models.IntegerField(
        default=1,
        validators=[MinValueValidator(0)]
    )
    
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='ACTIVO')
    destacado = models.BooleanField(default=False)
    
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_fin = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha de finalización de la oferta (opcional)"
    )
    
    total_vistas = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Paquete Especial'
        verbose_name_plural = 'Paquetes Especiales'
        ordering = ['-fecha_inicio']
    
    def __str__(self):
        return f"{self.titulo} - ${self.precio_paquete}"
    
    def calcular_ahorro(self):
        if self.precio_individual_total > 0:
            return self.precio_individual_total - self.precio_paquete
        return Decimal('0.00')
    
    def porcentaje_descuento(self):
        if self.precio_individual_total > 0:
            return (self.calcular_ahorro() / self.precio_individual_total) * 100
        return Decimal('0.00')