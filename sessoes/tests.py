from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Filme, Ingresso, Sala, Sessao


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

    def test_criar_sessao_em_sala_inativa_retorna_400(self):
        # Regra de negócio: não é permitido agendar sessão em sala com ativa=False.
        sala_inativa = Sala.objects.create(
            nome='Sala em Manutenção',
            capacidade=80,
            tipo='2d',
            ativa=False,
        )
        payload = {**self.payload, 'sala': sala_inativa.id}

        response = self.client.post(
            reverse('sessao-list'),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('sala', response.data)
        self.assertIn('inativa', str(response.data['sala']).lower())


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


class FilmeAPITests(APITestCase):
    def setUp(self):
        self.payload = {
            'titulo': 'Interestelar',
            'duracao_min': 169,
            'classificacao': '12',
            'sinopse': 'Uma equipe viaja por um buraco de minhoca no espaco.',
        }

    def test_crud_completo_filme(self):
        create_resp = self.client.post(
            reverse('filme-list'),
            self.payload,
            format='json',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        filme_id = create_resp.data['id']

        list_resp = self.client.get(reverse('filme-list'))
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 1)

        detail_url = reverse('filme-detail', args=[filme_id])
        detail_resp = self.client.get(detail_url)
        self.assertEqual(detail_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_resp.data['titulo'], self.payload['titulo'])

        put_resp = self.client.put(
            detail_url,
            {**self.payload, 'titulo': 'Interestelar IMAX', 'duracao_min': 170},
            format='json',
        )
        self.assertEqual(put_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(put_resp.data['titulo'], 'Interestelar IMAX')

        patch_resp = self.client.patch(
            detail_url,
            {'classificacao': '14'},
            format='json',
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data['classificacao'], '14')

        delete_resp = self.client.delete(detail_url)
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(
            self.client.get(detail_url).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_criar_filme_duracao_invalida_retorna_400(self):
        response = self.client.post(
            reverse('filme-list'),
            {**self.payload, 'duracao_min': 0},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('duracao_min', response.data)

    def test_estatisticas_filmes_retorna_totais_agregados_e_zero_sem_sessoes(self):
        # Valida a consulta agregada (annotate + Count/Sum) em GET /api/filmes/estatisticas/,
        # garantindo retorno 0 para filmes que ainda não possuem sessões cadastradas.
        filme_sem_sessao = Filme.objects.create(
            titulo='Duna Parte 2',
            duracao_min=166,
            classificacao='14',
            sinopse='Continua a jornada em Arrakis.',
        )
        filme_com_sessoes = Filme.objects.create(**self.payload)
        sala = Sala.objects.create(
            nome='Sala IMAX',
            capacidade=100,
            tipo='imax',
            ativa=True,
        )
        Sessao.objects.create(
            filme=filme_com_sessoes,
            sala=sala,
            horario='2030-05-01T18:00:00-03:00',
            preco_ingresso='35.00',
            lugares_total=100,
            lugares_ocupados=15,
            legendado=True,
        )
        Sessao.objects.create(
            filme=filme_com_sessoes,
            sala=sala,
            horario='2030-05-01T21:00:00-03:00',
            preco_ingresso='35.00',
            lugares_total=100,
            lugares_ocupados=25,
            legendado=False,
        )

        url = reverse('filme-estatisticas')
        self.assertEqual(url, '/api/filmes/estatisticas/')

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            [
                {
                    'id': filme_sem_sessao.id,
                    'titulo': filme_sem_sessao.titulo,
                    'total_sessoes': 0,
                    'total_lugares_ocupados': 0,
                },
                {
                    'id': filme_com_sessoes.id,
                    'titulo': filme_com_sessoes.titulo,
                    'total_sessoes': 2,
                    'total_lugares_ocupados': 40,
                },
            ],
        )


class SalaAPITests(APITestCase):
    def setUp(self):
        self.payload = {
            'nome': 'Sala IMAX 1',
            'capacidade': 120,
            'tipo': 'imax',
            'ativa': True,
        }

    def test_crud_completo_sala(self):
        create_resp = self.client.post(
            reverse('sala-list'),
            self.payload,
            format='json',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        sala_id = create_resp.data['id']

        detail_url = reverse('sala-detail', args=[sala_id])
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)

        patch_resp = self.client.patch(
            detail_url,
            {'ativa': False},
            format='json',
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertFalse(patch_resp.data['ativa'])

        delete_resp = self.client.delete(detail_url)
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_criar_sala_capacidade_invalida_retorna_400(self):
        response = self.client.post(
            reverse('sala-list'),
            {**self.payload, 'capacidade': 0},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('capacidade', response.data)

    def test_criar_sala_com_nome_duplicado_retorna_400(self):
        self.assertEqual(
            self.client.post(reverse('sala-list'), self.payload, format='json').status_code,
            status.HTTP_201_CREATED,
        )

        response = self.client.post(
            reverse('sala-list'),
            {**self.payload, 'capacidade': 80},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', response.data)


class IngressoAPITests(APITestCase):
    def setUp(self):
        self.filme = Filme.objects.create(
            titulo='Duna Parte 2',
            duracao_min=166,
            classificacao='14',
            sinopse='Continua a jornada em Arrakis.',
        )
        self.sala = Sala.objects.create(
            nome='Sala 1',
            capacidade=80,
            tipo='3d',
            ativa=True,
        )
        self.sessao = Sessao.objects.create(
            filme=self.filme,
            sala=self.sala,
            horario='2030-05-01T20:00:00-03:00',
            preco_ingresso='40.00',
            lugares_total=80,
            lugares_ocupados=0,
            legendado=True,
        )
        self.outra_sessao = Sessao.objects.create(
            filme=self.filme,
            sala=self.sala,
            horario='2030-05-02T20:00:00-03:00',
            preco_ingresso='40.00',
            lugares_total=80,
            lugares_ocupados=0,
            legendado=False,
        )
        self.payload = {
            'sessao': self.sessao.id,
            'codigo': 'ING-0001',
            'assento': 'A1',
            'tipo': 'inteira',
            'valor_pago': '40.00',
        }

    def test_crud_completo_ingresso_e_filtro_por_sessao(self):
        create_resp = self.client.post(
            reverse('ingresso-list'),
            self.payload,
            format='json',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertIn('data_compra', create_resp.data)
        ingresso_id = create_resp.data['id']

        self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'sessao': self.outra_sessao.id, 'codigo': 'ING-0002', 'assento': 'B1'},
            format='json',
        )

        filtro_resp = self.client.get(
            reverse('ingresso-list'),
            {'sessao': self.sessao.id},
        )
        self.assertEqual(filtro_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(filtro_resp.data), 1)
        self.assertEqual(filtro_resp.data[0]['id'], ingresso_id)

        filtro_invalido = self.client.get(reverse('ingresso-list'), {'sessao': 'abc'})
        self.assertEqual(filtro_invalido.status_code, status.HTTP_200_OK)
        self.assertEqual(filtro_invalido.data, [])

        detail_url = reverse('ingresso-detail', args=[ingresso_id])
        patch_resp = self.client.patch(
            detail_url,
            {'tipo': 'meia', 'valor_pago': '20.00'},
            format='json',
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data['tipo'], 'meia')

        delete_resp = self.client.delete(detail_url)
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_criar_ingresso_valor_pago_invalido_retorna_400(self):
        for valor in ('0.00', '-10.00'):
            with self.subTest(valor=valor):
                response = self.client.post(
                    reverse('ingresso-list'),
                    {**self.payload, 'valor_pago': valor},
                    format='json',
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn('valor_pago', response.data)

    def test_criar_ingresso_com_sessao_inexistente_retorna_400(self):
        response = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'sessao': 9999},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('sessao', response.data)

    def test_criar_ingresso_com_codigo_duplicado_retorna_400(self):
        self.assertEqual(
            self.client.post(reverse('ingresso-list'), self.payload, format='json').status_code,
            status.HTTP_201_CREATED,
        )

        response = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'assento': 'A2'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('codigo', response.data)

    def test_assento_duplicado_na_mesma_sessao_retorna_400_mas_permite_em_outra_sessao(self):
        self.assertEqual(
            self.client.post(reverse('ingresso-list'), self.payload, format='json').status_code,
            status.HTTP_201_CREATED,
        )

        # Mesmo assento na mesma sessao -> 400
        dup_resp = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'codigo': 'ING-0002'},
            format='json',
        )
        self.assertEqual(dup_resp.status_code, status.HTTP_400_BAD_REQUEST)

        # Mesmo assento em outra sessao -> 201 OK
        outra_resp = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'sessao': self.outra_sessao.id, 'codigo': 'ING-0003'},
            format='json',
        )
        self.assertEqual(outra_resp.status_code, status.HTTP_201_CREATED)

        # PATCH tentando mover outro ingresso para um assento ja ocupado na mesma sessao -> 400
        segundo_resp = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'codigo': 'ING-0004', 'assento': 'A2'},
            format='json',
        )
        self.assertEqual(segundo_resp.status_code, status.HTTP_201_CREATED)
        patch_dup = self.client.patch(
            reverse('ingresso-detail', args=[segundo_resp.data['id']]),
            {'assento': 'A1'},
            format='json',
        )
        self.assertEqual(patch_dup.status_code, status.HTTP_400_BAD_REQUEST)

    def test_normaliza_assento_para_maiusculas_e_bloqueia_duplicidade(self):
        # Assento com espaços e minúsculas (" a1 ") deve ser salvo como "A1".
        create_resp = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'assento': ' a1 '},
            format='json',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data['assento'], 'A1')
        self.assertEqual(
            Ingresso.objects.get(pk=create_resp.data['id']).assento,
            'A1',
        )

        # Novo ingresso na mesma sessão com "a1" colide com "A1" já salvo -> 400.
        dup_resp = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'codigo': 'ING-0002', 'assento': 'a1'},
            format='json',
        )
        self.assertEqual(dup_resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Ingresso.objects.filter(sessao=self.sessao).count(), 1)

        # Assento contendo apenas espaços deve ser rejeitado -> 400.
        vazio_resp = self.client.post(
            reverse('ingresso-list'),
            {**self.payload, 'codigo': 'ING-0003', 'assento': '   '},
            format='json',
        )
        self.assertEqual(vazio_resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('assento', vazio_resp.data)


class IntegridadeProtectTests(APITestCase):
    def setUp(self):
        self.filme = Filme.objects.create(
            titulo='Oppenheimer',
            duracao_min=180,
            classificacao='16',
            sinopse='Biografia de J. Robert Oppenheimer.',
        )
        self.sala = Sala.objects.create(
            nome='Sala VIP',
            capacidade=60,
            tipo='imax',
            ativa=True,
        )
        self.sessao = Sessao.objects.create(
            filme=self.filme,
            sala=self.sala,
            horario='2030-06-01T19:00:00-03:00',
            preco_ingresso='45.00',
            lugares_total=60,
            lugares_ocupados=1,
            legendado=True,
        )
        self.ingresso = Ingresso.objects.create(
            sessao=self.sessao,
            codigo='VIP-001',
            assento='C5',
            tipo='inteira',
            valor_pago='45.00',
        )

    def test_deletar_filme_em_uso_retorna_409_e_mantem_registro(self):
        response = self.client.delete(reverse('filme-detail', args=[self.filme.id]))

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('erro', response.data)
        self.assertTrue(Filme.objects.filter(pk=self.filme.id).exists())

    def test_deletar_sala_em_uso_retorna_409_e_mantem_registro(self):
        response = self.client.delete(reverse('sala-detail', args=[self.sala.id]))

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('erro', response.data)
        self.assertTrue(Sala.objects.filter(pk=self.sala.id).exists())

    def test_deletar_sessao_em_uso_retorna_409_e_mantem_registro(self):
        response = self.client.delete(reverse('sessao-detail', args=[self.sessao.id]))

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('erro', response.data)
        self.assertTrue(Sessao.objects.filter(pk=self.sessao.id).exists())

    def test_deletar_hierarquia_apos_remover_dependentes_retorna_204(self):
        self.assertEqual(
            self.client.delete(reverse('ingresso-detail', args=[self.ingresso.id])).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(
            self.client.delete(reverse('sessao-detail', args=[self.sessao.id])).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(
            self.client.delete(reverse('filme-detail', args=[self.filme.id])).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(
            self.client.delete(reverse('sala-detail', args=[self.sala.id])).status_code,
            status.HTTP_204_NO_CONTENT,
        )
