from rest_framework import viewsets

from .models import Sessao
from .serializers import SessaoSerializer


#cria os endpoints basicos do CRUD o GET, POST, PUT, PATCH, DELETE
class SessaoViewSet(viewsets.ModelViewSet):
    queryset = Sessao.objects.all()
    serializer_class = SessaoSerializer
