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

from urllib.parse import parse_qsl, urlparse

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
    def _get_url_from_tokens(token: str, iterator: iter) -> str:
        parsed = urlparse(token)
        if parsed.scheme and parsed.netloc:
            next(iterator, None)
            return token
        return ""

    @staticmethod
    def parse_curl_command(command: str, request: Request) -> Request:
        cmd_tokens = shlex.split(command)
        iterator = iter(cmd_tokens)

        headers = []
        method = "GET"
        body: dict[str, str | dict] = {
            "type": "none",
            "raw": "",
            "form_data": [],
            "urlencoded": [],
        }
        url = ""

        for token in iterator:
            url = CurlOperations._get_url_from_tokens(token, iterator)

            if token == "-X" or token == "--request":
                method = next(iterator, None)

            key, value = CurlOperations._extract_headers(token, iterator)
            if key and value:
                headers.append({"id": len(headers) + 1, "key": key, "value": value})

            body_type, body_content = CurlOperations._extract_form_data(token, iterator)
            if body_type is not None:
                body["type"] = body_type
                body[body_type].append(body_content)

            body_type, body_content = CurlOperations._extract_body(token, iterator)
            if body_type is not None:
                body["type"] = body_type
                body[body["type"]] = body_content

        method = "POST" if method == "GET" and body["type"] != "none" else method

        curl_request = Request(
            id=request.id,
            name=request.name,
            method=method,
            headers=RequestGroup.build_map_entry(headers),
            params=RequestGroup.build_map_entry(request.params),
            url=url,
            body=body,
            scripts=request.scripts,
        )

        return curl_request
