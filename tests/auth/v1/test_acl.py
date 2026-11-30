# -*- coding: utf-8 -*-
# Copyright (c) 2025. All rights reserved.
# Licensed under the MIT License. See LICENSE file in the project root for details.

"""Unit tests for auth functions."""

import json

import pytest

from nmtfast.auth.v1.acl import AuthSuccess, check_acl
from nmtfast.auth.v1.exceptions import AuthorizationError
from nmtfast.settings.v1.schemas import SectionACL


@pytest.mark.asyncio
async def test_check_acl_payload_none():
    """
    Tests the check_acl function when the payload argument is None.

    Ensures that the function correctly handles the case where no payload is provided.
    """
    acls = [SectionACL(section_regex="widgets", permissions=["read"])]
    # pass empty dict to satisfy function type annotation for payload
    result = await check_acl(section="widgets", acls=acls, method="read", payload={})
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_section_regex_no_match():
    """
    Tests the check_acl function when the section_regex does not match the section.

    Verifies that the function returns False when the section does not match any ACL.
    """
    acls = [SectionACL(section_regex="users", permissions=["read"])]
    result = await check_acl(
        section="widgets", acls=acls, method="read", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_permission_star():
    """
    Tests the check_acl function when the permissions list contains "*".

    Ensures that the function grants access when the permissions list contains "*".
    """
    acls = [SectionACL(section_regex="widgets", permissions=["*"])]
    result = await check_acl(section="widgets", acls=acls, method="delete")
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_permission_specific():
    """
    Tests the check_acl function when the permissions list contains specific methods.

    Verifies that the function grants access when the method is in the permissions list.
    """
    acls = [SectionACL(section_regex="widgets", permissions=["read", "write"])]
    result = await check_acl(section="widgets", acls=acls, method="write")
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_permission_denied():
    """
    Tests the check_acl function when the method is not in the permissions list.

    Ensures that the function denies access when the method is not in the permissions list.
    """
    acls = [SectionACL(section_regex="widgets", permissions=["read"])]
    result = await check_acl(
        section="widgets", acls=acls, method="delete", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_section_regex_no_match_raises():
    """
    Tests that check_acl raises AuthorizationError when no ACL section matches
    and raise_on_failure is True (default).
    """
    acls = [SectionACL(section_regex="users", permissions=["read"])]
    with pytest.raises(AuthorizationError):
        await check_acl(section="widgets", acls=acls, method="read")


@pytest.mark.asyncio
async def test_check_acl_permission_denied_raises():
    """
    Tests that check_acl raises AuthorizationError when a section matches but the
    requested method is not permitted and raise_on_failure is True (default).
    """
    acls = [SectionACL(section_regex="widgets", permissions=["read"])]
    with pytest.raises(AuthorizationError):
        await check_acl(section="widgets", acls=acls, method="delete")


@pytest.mark.asyncio
async def test_check_acl_tries_all_acls():
    """
    Tests that check_acl does not break early when the first ACL matches the section
    but lacks the required permission. It should continue checking subsequent ACLs.

    Regression test: previously, check_acl would raise/return False immediately if the
    first matching ACL did not have the needed permission, ignoring later ACLs that
    might grant access.
    """
    acls = [
        SectionACL(section_regex="widgets", permissions=["read"]),
        SectionACL(section_regex="widgets", permissions=["delete"]),
    ]
    result = await check_acl(section="widgets", acls=acls, method="delete")
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_tries_all_acls_raises_when_none_match():
    """
    Tests that check_acl raises AuthorizationError after exhausting all ACLs when
    none grant the required permission.
    """
    acls = [
        SectionACL(section_regex="widgets", permissions=["read"]),
        SectionACL(section_regex="widgets", permissions=["write"]),
    ]
    with pytest.raises(AuthorizationError):
        await check_acl(section="widgets", acls=acls, method="delete")


# Regression tests for full-string section regex matching (spec #67, ticket #64)


@pytest.mark.asyncio
async def test_check_acl_section_regex_prefix_collision_no_match():
    """
    Tests that an unanchored pattern does not grant access via prefix matching.

    Regression: "context1" must NOT grant access to section "context12".
    """
    acls = [SectionACL(section_regex="context1", permissions=["read"])]
    result = await check_acl(
        section="context12", acls=acls, method="read", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_section_regex_suffix_collision_no_match():
    """
    Tests that an unanchored pattern does not grant access via suffix matching.

    Regression: "gets" must NOT grant access to section "widgets".
    """
    acls = [SectionACL(section_regex="gets", permissions=["read"])]
    result = await check_acl(
        section="widgets", acls=acls, method="read", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_section_regex_substring_no_match():
    """
    Tests that an unanchored pattern does not grant access via substring matching.

    Regression: "idget" must NOT grant access to section "widgets".
    """
    acls = [SectionACL(section_regex="idget", permissions=["read"])]
    result = await check_acl(
        section="widgets", acls=acls, method="read", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_section_regex_exact_literal_match():
    """
    Tests that an exact literal pattern grants access to the matching section.
    """
    acls = [SectionACL(section_regex="widgets", permissions=["read"])]
    result = await check_acl(section="widgets", acls=acls, method="read")
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_section_regex_anchored_pattern_match():
    """
    Tests that an explicitly anchored pattern continues to grant access.
    """
    acls = [SectionACL(section_regex=r"^widgets$", permissions=["read"])]
    result = await check_acl(section="widgets", acls=acls, method="read")
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_section_regex_wildcard_match():
    """
    Tests that the explicit wildcard pattern grants access to any section.
    """
    acls = [SectionACL(section_regex=".*", permissions=["read"])]
    result = await check_acl(section="anything", acls=acls, method="read")
    assert result is True


@pytest.mark.asyncio
async def test_check_acl_section_regex_intentional_prefix_wildcard():
    """
    Tests that an intentional prefix wildcard grants access to prefixed
    sections but not to shorter names.

    "widgets.*" matches "widgets" and "widgets-admin", but not "widget".
    """
    acls = [SectionACL(section_regex="widgets.*", permissions=["read"])]
    assert await check_acl(section="widgets", acls=acls, method="read") is True
    assert await check_acl(section="widgets-admin", acls=acls, method="read") is True
    result = await check_acl(
        section="widget", acls=acls, method="read", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_section_regex_empty_pattern_no_match():
    """
    Tests that an empty section_regex grants access to no non-empty section.

    Regression: an empty pattern must fail closed, not act as a wildcard.
    """
    acls = [SectionACL(section_regex="", permissions=["read"])]
    result = await check_acl(
        section="widgets", acls=acls, method="read", raise_on_failure=False
    )
    assert result is False


@pytest.mark.asyncio
async def test_check_acl_section_regex_empty_pattern_raises():
    """
    Tests that an empty section_regex raises AuthorizationError when
    raise_on_failure is True (default).
    """
    acls = [SectionACL(section_regex="", permissions=["read"])]
    with pytest.raises(AuthorizationError):
        await check_acl(section="widgets", acls=acls, method="read")


# Placeholders for future filter tests


@pytest.mark.asyncio
async def test_check_acl_filter_allow():
    """
    Placeholder for future filter tests when filters are added (allow).

    This test will be implemented when filter functionality is added to check_acl.
    """
    # TODO: Implement filter tests when filters are added
    pass


@pytest.mark.asyncio
async def test_check_acl_filter_deny():
    """
    Placeholder for future filter tests when filters are added (deny).

    This test will be implemented when filter functionality is added to check_acl.
    """
    # TODO: Implement filter tests when filters are added
    pass


def test_model_json_serialization():
    """
    Tests that the model can be properly converted to JSON.

    Ensures the entire AuthSuccess model (including ACLs) serializes to valid JSON.
    """
    acl = SectionACL(section_regex=".*", permissions=["read"])
    auth_success = AuthSuccess(name="test-client", acls=[acl])
    json_data = auth_success.model_dump_json()
    parsed = json.loads(json_data)

    assert parsed["name"] == "test-client"
    assert parsed["acls"][0]["section_regex"] == ".*"
    assert parsed["acls"][0]["permissions"] == ["read"]
