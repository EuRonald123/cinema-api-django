from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Filme, Sala, Sessao


class SessaoCRUDTests(APITestCase):
    def setUp(self):
        self.filme = Filme.objects.create(
            titulo='Filme de teste',
            duracao_min=120,
            classificacao='12',
            sinopse='Sinopse de teste.',
        )
        self.filme_atualizado = Filme.objects.create(
            titulo='Filme atualizado',
            duracao_min=140,
            classificacao='14',
            sinopse='Outra sinopse.',
        )
        self.sala = Sala.objects.create(
            nome='Sala 1',
            capacidade=100,
            tipo='2d',
            ativa=True,
        )
        self.sala_atualizada = Sala.objects.create(
            nome='Sala 2',
            capacidade=120,
            tipo='imax',
            ativa=True,
        )
        self.payload = {
            'filme': self.filme.id,
            'sala': self.sala.id,
            'horario': '2030-05-01T20:00:00-03:00',
            'preco_ingresso': '25.50',
            'lugares_total': 100,
            'lugares_ocupados': 10,
            'legendado': True,
        }

    def criar_sessao(self):
        response = self.client.post(
            reverse('sessao-list'),
            self.payload,
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return response.data

    def test_listar_sessoes(self):
        self.criar_sessao()

        response = self.client.get(reverse('sessao-list'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 1)

    def test_criar_sessao_valida_retorna_campos_gerados(self):
        response = self.client.post(
            reverse('sessao-list'),
            self.payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('id', response.data)
        self.assertIsInstance(response.data['id'], int)
        self.assertIn('criado_em', response.data)
        self.assertTrue(response.data['criado_em'])

    def test_criar_sessao_ignora_id_e_criado_em_enviados(self):
        existente = self.criar_sessao()
        payload = {
            **self.payload,
            'id': 999,
            'criado_em': '2000-01-01T00:00:00Z',
        }

        response = self.client.post(
            reverse('sessao-list'),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(response.data['id'], 999)
        self.assertGreater(response.data['id'], existente['id'])
        self.assertNotEqual(response.data['criado_em'], payload['criado_em'])

    def test_detalhar_sessao_existente_retorna_contrato_completo(self):
        sessao = self.criar_sessao()

        response = self.client.get(
            reverse('sessao-detail', args=[sessao['id']])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            set(response.data),
            {
                'id',
                'filme',
                'sala',
                'horario',
                'preco_ingresso',
                'lugares_total',
                'lugares_ocupados',
                'legendado',
                'criado_em',
            },
        )

    def test_detalhar_sessao_inexistente_retorna_404(self):
        response = self.client.get(reverse('sessao-detail', args=[9999]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_substituir_sessao_com_put(self):
        sessao = self.criar_sessao()
        payload = {
            **self.payload,
            'filme': self.filme_atualizado.id,
            'sala': self.sala_atualizada.id,
            'preco_ingresso': '30.00',
        }

        response = self.client.put(
            reverse('sessao-detail', args=[sessao['id']]),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['filme'], payload['filme'])
        self.assertEqual(response.data['sala'], payload['sala'])
        self.assertEqual(response.data['preco_ingresso'], payload['preco_ingresso'])
        sessao_atualizada = Sessao.objects.get(pk=sessao['id'])
        self.assertEqual(sessao_atualizada.filme_id, payload['filme'])
        self.assertEqual(sessao_atualizada.sala_id, payload['sala'])
        self.assertEqual(
            str(sessao_atualizada.preco_ingresso),
            payload['preco_ingresso'],
        )

    def test_put_incompleto_retorna_400(self):
        sessao = self.criar_sessao()

        response = self.client.put(
            reverse('sessao-detail', args=[sessao['id']]),
            {'filme': self.filme.id},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_altera_apenas_preco_ingresso(self):
        sessao = self.criar_sessao()
        payload = {'preco_ingresso': '35.00'}

        response = self.client.patch(
            reverse('sessao-detail', args=[sessao['id']]),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['preco_ingresso'], payload['preco_ingresso'])
        for campo, valor in self.payload.items():
            if campo != 'preco_ingresso':
                self.assertEqual(response.data[campo], valor)
        sessao_atualizada = Sessao.objects.get(pk=sessao['id'])
        self.assertEqual(
            str(sessao_atualizada.preco_ingresso),
            payload['preco_ingresso'],
        )
        self.assertEqual(sessao_atualizada.filme_id, self.payload['filme'])
        self.assertEqual(sessao_atualizada.sala_id, self.payload['sala'])

    def test_remover_sessao_retorna_204_e_remove_recurso(self):
        sessao = self.criar_sessao()
        detail_url = reverse('sessao-detail', args=[sessao['id']])

        response = self.client.delete(detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(response.data)
        self.assertEqual(
            self.client.get(detail_url).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_delete_na_lista_retorna_405(self):
        response = self.client.delete(reverse('sessao-list'))

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class SessaoValidacaoTests(APITestCase):
    def setUp(self):
        self.filme = Filme.objects.create(
            titulo='Filme de teste',
            duracao_min=120,
            classificacao='12',
            sinopse='Sinopse de teste.',
        )
        self.sala = Sala.objects.create(
            nome='Sala 1',
            capacidade=100,
            tipo='2d',
            ativa=True,
        )
        self.payload = {
            'filme': self.filme.id,
            'sala': self.sala.id,
            'horario': '2030-05-01T20:00:00-03:00',
            'preco_ingresso': '25.50',
            'lugares_total': 100,
            'lugares_ocupados': 10,
            'legendado': True,
        }

    def test_preco_zero_ou_negativo_retorna_400(self):
        for preco in ('0', '-10.00'):
            with self.subTest(preco=preco):
                payload = {**self.payload, 'preco_ingresso': preco}

                response = self.client.post(
                    reverse('sessao-list'),
                    payload,
                    format='json',
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST,
                )
                self.assertIn('preco_ingresso', response.data)
                self.assertIn(
                    'maior que zero',
                    str(response.data['preco_ingresso']),
                )

    def test_criar_com_lugares_ocupados_acima_do_total_retorna_400(self):
        payload = {
            **self.payload,
            'lugares_total': 50,
            'lugares_ocupados': 51,
        }

        response = self.client.post(
            reverse('sessao-list'),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('lugares_ocupados', response.data)
        self.assertIn(
            'não podem ultrapassar',
            str(response.data['lugares_ocupados']),
        )

    def test_patch_com_lugares_ocupados_acima_do_total_retorna_400(self):
        criar_response = self.client.post(
            reverse('sessao-list'),
            self.payload,
            format='json',
        )
        self.assertEqual(
            criar_response.status_code,
            status.HTTP_201_CREATED,
        )

        response = self.client.patch(
            reverse('sessao-detail', args=[criar_response.data['id']]),
            {'lugares_ocupados': 101},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('lugares_ocupados', response.data)
        self.assertIn(
            'não podem ultrapassar',
            str(response.data['lugares_ocupados']),
        )

    def test_lugares_total_acima_da_capacidade_da_sala_retorna_400(self):
        payload = {
            **self.payload,
            'lugares_total': 101,
            'lugares_ocupados': 0,
        }

        response = self.client.post(
            reverse('sessao-list'),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('lugares_total', response.data)
        self.assertIn(
            'capacidade da sala',
            str(response.data['lugares_total']),
        )

    def test_criar_sessao_com_fk_inexistente_retorna_400(self):
        for campo in ('filme', 'sala'):
            with self.subTest(campo=campo):
                payload = {**self.payload, campo: 9999}

                response = self.client.post(
                    reverse('sessao-list'),
                    payload,
                    format='json',
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST,
                )
                self.assertIn(campo, response.data)


class SessaoRegrasEFiltrosTests(APITestCase):
    def setUp(self):
        self.payload_base = {
            'horario': '2030-05-01T20:00:00-03:00',
            'preco_ingresso': '25.50',
            'lugares_total': 100,
            'lugares_ocupados': 10,
            'legendado': True,
        }

    def obter_filme(self, titulo):
        filme, _ = Filme.objects.get_or_create(
            titulo=titulo,
            defaults={
                'duracao_min': 130,
                'classificacao': '12',
                'sinopse': f'Sinopse de {titulo}.',
            },
        )
        return filme

    def obter_sala(self, nome, capacidade=100):
        sala, _ = Sala.objects.get_or_create(
            nome=nome,
            defaults={
                'capacidade': capacidade,
                'tipo': '2d',
                'ativa': True,
            },
        )
        return sala

    def criar_sessao(self, titulo_filme, nome_sala, **campos):
        filme = self.obter_filme(titulo_filme)
        sala = self.obter_sala(nome_sala)
        payload = {
            **self.payload_base,
            'filme': filme.id,
            'sala': sala.id,
            **campos,
        }
        response = self.client.post(
            reverse('sessao-list'),
            payload,
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return response.data

    def test_filtrar_sessoes_por_filme_texto_e_id(self):
        s1 = self.criar_sessao('Interstellar', 'Sala 1')
        s2 = self.criar_sessao('Interestelar', 'Sala 2')
        self.criar_sessao('Duna', 'Sala 1')

        resp_texto = self.client.get(reverse('sessao-list'), {'filme': 'Inter'})
        self.assertEqual(resp_texto.status_code, status.HTTP_200_OK)
        self.assertEqual(
            {sessao['filme'] for sessao in resp_texto.data},
            {s1['filme'], s2['filme']},
        )

        resp_id = self.client.get(reverse('sessao-list'), {'filme': s1['filme']})
        self.assertEqual(resp_id.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_id.data), 1)
        self.assertEqual(resp_id.data[0]['filme'], s1['filme'])

    def test_filtrar_sessoes_por_sala_texto_e_id(self):
        s1 = self.criar_sessao('Interstellar', 'Sala 1')
        self.criar_sessao('Duna', 'Sala 1')
        self.criar_sessao('Interestelar', 'Sala 2')

        resp_texto = self.client.get(reverse('sessao-list'), {'sala': 'Sala 1'})
        self.assertEqual(resp_texto.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_texto.data), 2)
        self.assertEqual({s['sala'] for s in resp_texto.data}, {s1['sala']})

        resp_id = self.client.get(reverse('sessao-list'), {'sala': s1['sala']})
        self.assertEqual(resp_id.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_id.data), 2)
        self.assertEqual({s['sala'] for s in resp_id.data}, {s1['sala']})

    def test_combinar_filtros_de_filme_e_sala(self):
        s1 = self.criar_sessao('Interstellar', 'Sala 1')
        self.criar_sessao('Interestelar', 'Sala 2')
        self.criar_sessao('Duna', 'Sala 1')
        self.criar_sessao('Duna', 'Sala 2')

        response = self.client.get(
            reverse('sessao-list'),
            {'filme': s1['filme'], 'sala': s1['sala']},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['filme'], s1['filme'])
        self.assertEqual(response.data[0]['sala'], s1['sala'])

    def test_resumo_com_sessoes_cadastradas(self):
        self.criar_sessao(
            'Interstellar',
            'Sala 1',
            lugares_total=100,
            lugares_ocupados=100,
            legendado=True,
        )
        self.criar_sessao(
            'Duna',
            'Sala 2',
            lugares_total=80,
            lugares_ocupados=50,
            legendado=False,
        )
        self.criar_sessao(
            'Interestelar',
            'Sala 3',
            lugares_total=50,
            lugares_ocupados=10,
            legendado=True,
        )

        response = self.client.get('/api/sessoes/resumo/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                'total_sessoes': 3,
                'sessoes_legendadas': 2,
                'sessoes_lotadas': 1,
                'total_lugares': 230,
                'total_lugares_ocupados': 160,
                'lugares_disponiveis': 70,
            },
        )

    def test_resumo_com_banco_vazio_retorna_totais_zero(self):
        response = self.client.get('/api/sessoes/resumo/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                'total_sessoes': 0,
                'sessoes_legendadas': 0,
                'sessoes_lotadas': 0,
                'total_lugares': 0,
                'total_lugares_ocupados': 0,
                'lugares_disponiveis': 0,
            },
        )

    def test_vender_ingresso_com_vaga_incrementa_ocupacao(self):
        sessao = self.criar_sessao(
            'Interstellar',
            'Sala 1',
            lugares_total=20,
            lugares_ocupados=4,
        )
        sessao_db = Sessao.objects.get(pk=sessao['id'])
        ocupados_antes = sessao_db.lugares_ocupados

        response = self.client.post(
            reverse('sessao-vender-ingresso', args=[sessao['id']]),
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data['mensagem'],
            'Ingresso vendido com sucesso.',
        )
        self.assertIn('sessao', response.data)
        self.assertEqual(
            response.data['sessao']['lugares_ocupados'],
            ocupados_antes + 1,
        )
        sessao_db.refresh_from_db()
        self.assertEqual(sessao_db.lugares_ocupados, ocupados_antes + 1)

    def test_vender_ingresso_em_sessao_lotada_retorna_409(self):
        sessao = self.criar_sessao(
            'Interstellar',
            'Sala 1',
            lugares_total=20,
            lugares_ocupados=20,
        )
        sessao_db = Sessao.objects.get(pk=sessao['id'])
        ocupados_antes = sessao_db.lugares_ocupados

        response = self.client.post(
            reverse('sessao-vender-ingresso', args=[sessao['id']]),
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('erro', response.data)
        self.assertIn('Sessão lotada', response.data['erro'])
        self.assertIn('Não há lugares disponíveis', response.data['erro'])
        sessao_db.refresh_from_db()
        self.assertEqual(sessao_db.lugares_ocupados, ocupados_antes)

    def test_vender_ingresso_para_id_inexistente_retorna_404(self):
        response = self.client.post(
            reverse('sessao-vender-ingresso', args=[9999]),
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
