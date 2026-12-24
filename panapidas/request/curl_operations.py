# curl_operations.py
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

import json
import shlex

from urllib.parse import parse_qsl, urlparse, urlsplit

from panapidas.model.requests import Request, RequestGroup


class CurlOperations:

    @staticmethod
    def _extract_headers(token: str, iterator: iter) -> tuple[str | None, str | None]:
        header_str = None
        if token.startswith("--header="):
            header_str = token.split("=", 1)[1]
        if token == "-H" or token == "--header":
            header_str = next(iterator, None)

        if header_str is not None and ":" in header_str:
            key, _, val = header_str.partition(":")
            return key.strip(), val.strip()

        return None, None

    @staticmethod
    def _extract_form_data(token: str, iterator: iter) -> tuple[str | None, str | None]:
        if token == "-F" or token == "--form":
            form_data = next(iterator, None)
            parsed_form_data = dict(parse_qsl(form_data))
            key = next(iter(parsed_form_data), None)

            if key is None:
                return None, None
            return "form_data", {"key": key, "value": parsed_form_data[key]}

        elif token.startswith("--form="):
            return "form_data", token.split("=", 1)[1]

        return None, None

    @staticmethod
    def _extract_urlencoded(token: str, iterator: iter) -> dict | None:
        if token == "--data-urlencode":
            data = next(iterator, None)
            parsed_data = dict(parse_qsl(data))
            key = next(iter(parsed_data), None)

            if key is None:
                return None
            return {"key": key, "value": parsed_data[key]}

        return None

    @staticmethod
    def _extract_body(token: str, iterator: iter) -> tuple[str | None, str | None]:
        if (
            token == "-d"
            or token == "--data"
            or token == "--data-raw"
            or token == "--json"
        ):
            body = next(iterator, None)
            try:
                return "raw", json.dumps(json.loads(body), indent=4) if body else None
            except Exception:
                pass

            try:
                parsed_body = dict(parse_qsl(body))
                return "urlencoded", [
                    {"key": key, "value": parsed_body[key]}
                    for key in parsed_body.keys()
                ]
            except Exception:
                pass

            return "raw", body

        elif token.startswith(("--data=", "--data-raw=")):
            return "raw", token.split("=", 1)[1]
        return None, None

    @staticmethod
    def normalizar_url(url: str) -> str:
        url = url.strip()
        if not url:
            return url
        if "://" not in url:
            return "http://" + url
        return url

    @staticmethod
    def _get_url_from_token(token: str, iterator: iter) -> tuple[str | None, list]:
        if token.startswith("-") or token.isdigit():
            return None, []

        parsed = urlparse(CurlOperations.normalizar_url(token))

        if parsed.scheme and parsed.netloc:
            query = parse_qsl(parsed.query)
            url = parsed._replace(query="", fragment="")
            return url.geturl(), [
                {"id": i, "key": q[0], "value": q[1]} for i, q in enumerate(query)
            ]
        return None, []

    @staticmethod
    def _convert_map_entry_to_str(itens: list, option: str, sep: str = ":") -> str:
        command = ""
        for item in itens:
            command += f' {option} "{item.key}{sep}{item.value}" \ \n'
        return command

    @staticmethod
    def build_curl_command(request: Request) -> str:

        command = "curl "
        command += f"--request {request.method} " if request.method != "GET" else ""

        params = ""
        for index, param in enumerate(request.params):
            params += "&" if index > 0 else "?"
            params += f"{param.key}={param.value}"

        command += CurlOperations._convert_map_entry_to_str(request.headers, "--header")

        if request.body["type"] == "raw":
            command += f' --data \'{"".join(request.body["raw"].splitlines())}\''
        elif request.body["type"] == "form_data":
            command += CurlOperations._convert_map_entry_to_str(
                request.body["form_data"], "--form", "="
            )
        elif request.body["type"] == "urlencoded":
            command += CurlOperations._convert_map_entry_to_str(
                request.body["urlencoded"], "--data-urlencode", "="
            )

        command += (
            f" '{request.url}{params}'" if len(params) > 0 else f" '{request.url}'"
        )

        return command

    @staticmethod
    def skip_options(token: str, iterator: iter):
        options = [
            "--proxy",
            "--data-binary",
            "--data-raw",
            "--user",
            "--cookie",
            "--output",
            "--upload-file",
            "--config",
            "--cacert",
            "--cert",
            "--key",
            "--resolve",
            "--connect-to",
            "--limit-rate",
            "--max-time ",
            "--retry",
            "-T",
            "--upload-file",
        ]

        if token in options:
            next(iterator, None)

    @staticmethod
    def parse_curl_command(command: str, request: Request) -> Request:
        cmd_tokens = shlex.split(command)
        iterator = iter(cmd_tokens[1:])

        headers = []
        method = "GET"
        body: dict[str, str | dict] = {
            "type": "none",
            "raw": "",
            "form_data": [],
            "urlencoded": [],
        }
        url = ""
        params = []

        for token in iterator:
            CurlOperations.skip_options(token, iterator)

            if token == "-X" or token == "--request":
                method = next(iterator, None)
                continue

            key, value = CurlOperations._extract_headers(token, iterator)
            if key and value:
                headers.append({"id": len(headers) + 1, "key": key, "value": value})

            urlencoded = CurlOperations._extract_urlencoded(token, iterator)

            if urlencoded is not None:
                body["type"] = "urlencoded"
                body["urlencoded"].append(urlencoded)

            body_type, body_content = CurlOperations._extract_form_data(token, iterator)
            if body_type is not None:
                body["type"] = body_type
                body[body_type].append(body_content)

            body_type, body_content = CurlOperations._extract_body(token, iterator)
            if body_type is not None:
                body["type"] = body_type
                body[body["type"]] = body_content

            finded_url, finded_params = CurlOperations._get_url_from_token(
                token, iterator
            )
            if finded_url is not None:
                url = finded_url
                params = finded_params

        method = "POST" if method == "GET" and body["type"] != "none" else method

        curl_request = Request(
            id=request.id,
            name=request.name,
            method=method,
            headers=RequestGroup.build_map_entry(headers),
            params=RequestGroup.build_map_entry(params),
            url=url,
            body=body,
            scripts=request.scripts,
        )

        return curl_request
