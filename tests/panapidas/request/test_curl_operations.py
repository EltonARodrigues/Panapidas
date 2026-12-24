# test_curl_operations.py
#
# Copyright 2026 Elton de Andrade Rodrigues
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, version 3.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-only

import unittest

from panapidas.request.curl_operations import CurlOperations
from panapidas.model.requests import Request
from panapidas.model.map_entry import MapEntry

class TestCurlOperations(unittest.TestCase):

    def test_create_curl_command(self):
        curl_commands = [
            {
                "command": "curl https://api.exemplo.com/dados",
                "result": {
                    "url": "https://api.exemplo.com/dados",
                    "method": "GET",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -H 'Authorization: Bearer TOKEN' https://api.exemplo.com/dados",
                "result": {
                    "url": "https://api.exemplo.com/dados",
                    "method": "GET",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1, key="Authorization", value="Bearer TOKEN", active=True
                        )
                    ],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -H 'Authorization: Bearer TOKEN' -H 'Accept: application/json' -H 'User-Agent: MeuApp/1.0' https://api.exemplo.com/dados",
                "result": {
                    "url": "https://api.exemplo.com/dados",
                    "method": "GET",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1, key="Authorization", value="Bearer TOKEN", active=True
                        ),
                        MapEntry(
                            id=1, key="Accept", value="application/json", active=True
                        ),
                        MapEntry(
                            id=1, key="User-Agent", value="MeuApp/1.0", active=True
                        ),
                    ],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": 'curl -X POST -H \'Content-Type: application/json\' -d \'{"nome": "João", "email": "joao@email.com"}\' https://api.exemplo.com/usuarios',
                "result": {
                    "url": "https://api.exemplo.com/usuarios",
                    "method": "POST",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/json",
                            active=True,
                        ),
                        MapEntry(
                            id=1, key="Accept", value="application/json", active=True
                        ),
                        MapEntry(
                            id=1, key="User-Agent", value="MeuApp/1.0", active=True
                        ),
                    ],
                    "body": {
                        "type": "raw",
                        "raw": '{\n    "nome": "Jo\\u00e3o",\n    "email": "joao@email.com"\n}',
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com/login -d 'usuario=admin&senha=123456'",
                "result": {
                    "url": "https://api.exemplo.com/login",
                    "method": "POST",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "urlencoded",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [
                            MapEntry(
                                id=1,
                                key="usuario",
                                value="admin",
                                active=True,
                            ),
                            MapEntry(
                                id=1,
                                key="senha",
                                value="123456",
                                active=True,
                            ),
                        ],
                    },
                },
            },
            {
                "command": "curl -X PUT https://api.exemplo.com/usuarios/1 -H 'Content-Type: application/json' -d '{\"nome\": \"João Silva\"}'",
                "result": {
                    "url": "https://api.exemplo.com/usuarios/1",
                    "method": "PUT",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/json",
                            active=True,
                        )
                    ],
                    "body": {
                        "type": "raw",
                        "raw": '{\n"nome": "João Silva"\n}',
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X PATCH https://api.exemplo.com/usuarios/1 -H 'Content-Type: application/json' -d '{\"email\": \"novo@email.com\"}'",
                "result": {
                    "url": "https://api.exemplo.com/usuarios/1",
                    "method": "PATCH",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/json",
                            active=True,
                        )
                    ],
                    "body": {
                        "type": "raw",
                        "raw": '{\n"email": "novo@email.com"\n}',
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X DELETE https://api.exemplo.com/usuarios/1",
                "result": {
                    "url": "https://api.exemplo.com/usuarios/1",
                    "method": "DELETE",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --connect-timeout 10 https://api.exemplo.com",
                "result": {
                    "url": "https://api.exemplo.com",
                    "method": "GET",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --retry 3 --retry-delay 2 https://api.exemplo.com",
                "result": {
                    "url": "https://api.exemplo.com",
                    "method": "GET",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -u usuario:senha https://api.exemplo.com/privado",
                "result": {
                    "url": "https://api.exemplo.com/privado",
                    "method": "GET",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --cert cliente.crt --key cliente.key https://api.exemplo.com/seguro",
                "result": {
                    "url": "https://api.exemplo.com/seguro",
                    "method": "GET",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com -H 'Content-Type: application/json' -d '{\"chave\": \"valor\"}'",
                "result": {
                    "url": "https://api.exemplo.com",
                    "method": "POST",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/json",
                            active=True,
                        )
                    ],
                    "body": {
                        "type": "raw",
                        "raw": '{\n"chave": "valor"\n}',
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com/upload -F 'arquivo=@foto.jpg' -F 'nome=Foto'",
                "result": {
                    "url": "https://api.exemplo.com/upload",
                    "method": "POST",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "form_data",
                        "raw": "",
                        "form_data": [
                            {"key": "arquivo", "value": "@foto.jpg"},
                            {"key": "nome", "value": "Foto"},
                        ],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com --data-urlencode 'nome=João Silva' --data-urlencode 'email=joao@email.com'",
                "result": {
                    "url": "https://api.exemplo.com",
                    "method": "POST",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "urlencoded",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [
                            MapEntry(
                                id=1,
                                key="nome",
                                value="João Silva",
                                active=True,
                            ),
                            MapEntry(
                                id=1,
                                key="email",
                                value="joao@email.com",
                                active=True,
                            ),
                        ],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com/upload -H 'Content-Type: application/octet-stream' --data-binary @arquivo.bin",
                "result": {
                    "url": "https://api.exemplo.com/upload",
                    "method": "POST",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/octet-stream",
                            active=True,
                        ),
                    ],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -o resposta.json https://api.exemplo.com/dados",
                "result": {
                    "url": "https://api.exemplo.com/dados",
                    "method": "GET",
                    "params": [],
                    "headers": "",
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -x http://proxy.example.com:8080 https://api.exemplo.com/data",
                "result": {
                    "url": "https://api.exemplo.com/data",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com/upload -H 'Content-Type: application/octet-stream' --data-binary @arquivo.bin",
                "result": {
                    "url": "https://api.exemplo.com/upload",
                    "method": "POST",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/octet-stream",
                            active=True,
                        ),
                    ],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -X POST https://api.exemplo.com/items -H 'Content-Type: application/json' --data-raw '{\"name\":\"widget\"}'",
                "result": {
                    "url": "https://api.exemplo.com/items",
                    "method": "POST",
                    "params": [],
                    "headers": [
                        MapEntry(
                            id=1,
                            key="Content-Type",
                            value="application/json",
                            active=True,
                        ),
                    ],
                    "body": {
                        "type": "raw",
                        "raw": '{"name":"widget"}',
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -u admin:senha123 https://api.exemplo.com/protegido",
                "result": {
                    "url": "https://api.exemplo.com/protegido",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -b 'sessao=abc123' https://api.exemplo.com/perfil",
                "result": {
                    "url": "https://api.exemplo.com/perfil",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -o resposta.json https://api.exemplo.com/dados",
                "result": {
                    "url": "https://api.exemplo.com/dados",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl -T arquivo.txt https://api.exemplo.com/upload/arquivo.txt",
                "result": {
                    "url": "https://api.exemplo.com/upload/arquivo.txt",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --config curlrc.txt https://api.exemplo.com/config",
                "result": {
                    "url": "https://api.exemplo.com/config",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --cacert /etc/ssl/certs/ca.pem https://api.exemplo.com/seguro",
                "result": {
                    "url": "https://api.exemplo.com/seguro",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --cert client.pem --key client.key https://api.exemplo.com/mtls",
                "result": {
                    "url": "https://api.exemplo.com/mtls",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --key client.key --cert client.pem https://api.exemplo.com/mtls",
                "result": {
                    "url": "https://api.exemplo.com/mtls",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --resolve api.exemplo.com:443:192.168.1.100 https://api.exemplo.com/data",
                "result": {
                    "url": "https://api.exemplo.com/data",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --connect-to api.exemplo.com:443:backend.exemplo.com:8443 https://api.exemplo.com/data",
                "result": {
                    "url": "https://api.exemplo.com/data",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --limit-rate 100k https://api.exemplo.com/arquivo-grande.zip",
                "result": {
                    "url": "https://api.exemplo.com/arquivo-grande.zip",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --max-time 30 https://api.exemplo.com/lento",
                "result": {
                    "url": "https://api.exemplo.com/lento",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
            {
                "command": "curl --retry 3 https://api.exemplo.com/instavel",
                "result": {
                    "url": "https://api.exemplo.com/instavel",
                    "method": "GET",
                    "params": [],
                    "headers": [],
                    "body": {
                        "type": "none",
                        "raw": "",
                        "form_data": [],
                        "urlencoded": [],
                    },
                },
            },
        ]

        for curl in curl_commands:
            mockRequest = Request()
            request = CurlOperations.parse_curl_command(curl["command"], mockRequest)
            self.assertEqual(
                request.url,
                curl["result"]["url"],
                msg=f"{curl}",
            )
            self.assertEqual(
                request.method,
                curl["result"]["method"],
                msg=f"{curl}",
            )
            self.assertEqual(
                request.body["type"],
                curl["result"]["body"]["type"],
                msg=f"{curl}",
            )
            self.assertEqual(
                [(e.key, e.value) for e in request.body["urlencoded"]],
                [(e.key, e.value) for e in curl["result"]["body"]["urlencoded"]],
                msg=f"{curl}",
            )
            self.assertEqual(
                [(e.key, e.value) for e in request.params],
                [(e.key, e.value) for e in curl["result"]["params"]],
                msg=f"{curl}",
            )


if __name__ == "__main__":
    unittest.main()
