# Generate OpenAPI 3.0 (YAML) and Postman Collection (JSON) files based on the canvas contract.
# Files will be saved to /mnt/data and made available to download.

openapi_yaml = """openapi: 3.0.3
info:
  title: University Units API
  version: "1.0.0"
  description: |
    Full OpenAPI 3.0 specification for the University Units & Subunits API (v1).
    Covers units, memberships, change feed, and webhooks; aligned with the JSON
    contract in the working doc.
servers:
  - url: https://api.univ.ac.id/v1
    description: Production
tags:
  - name: Units
  - name: Memberships
  - name: Changes
  - name: Webhooks
security:
  - oauth2: [units.read]
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        clientCredentials:
          tokenUrl: https://sso.univ.ac.id/oauth/token
          scopes:
            units.read: Read units and related data
            units.write: Create or modify units
            memberships.write: Create or modify memberships
            hooks.manage: Create or delete webhook subscriptions
  parameters:
    Page:
      in: query
      name: page
      description: Page number (1-based)
      schema: { type: integer, minimum: 1, default: 1 }
    PerPage:
      in: query
      name: per_page
      description: Items per page (max 200)
      schema: { type: integer, minimum: 1, maximum: 200, default: 25 }
    Sort:
      in: query
      name: sort
      description: Sort fields, prefix with '-' for desc (e.g., "type,-name")
      schema: { type: string }
    Type:
      in: query
      name: type
      description: Unit type filter
      schema:
        type: string
        enum: [UNIVERSITY, RECTORATE, FACULTY, SCHOOL, DEPARTMENT, PROGRAM, CENTER, INSTITUTE, UPT, LAB, BAGIAN, SUBBAG]
    Status:
      in: query
      name: status
      description: Unit status filter
      schema: { type: string, enum: [ACTIVE, INACTIVE, MERGED, ARCHIVED] }
    ParentId:
      in: query
      name: parent_id
      description: Parent unit id
      schema: { type: string, format: uuid }
    ValidAt:
      in: query
      name: valid_at
      description: State at specific date (YYYY-MM-DD)
      schema: { type: string, format: date }
    UpdatedSince:
      in: query
      name: updated_since
      description: Only resources updated since this timestamp (RFC3339)
      schema: { type: string, format: date-time }
    Level:
      in: query
      name: level
      description: Depth/level from root (0=UNIVERSITY)
      schema: { type: integer, minimum: 0 }
    Code:
      in: query
      name: code
      schema: { type: string }
    Slug:
      in: query
      name: slug
      schema: { type: string }
    Alias:
      in: query
      name: alias
      schema: { type: string }
    All:
      in: query
      name: all
      description: Return all matches (true) or best match (false)
      schema: { type: boolean, default: false }
    Depth:
      in: query
      name: depth
      description: Maximum depth for tree traversal (null for unlimited)
      schema: { type: integer, minimum: 0, nullable: true }
    Include:
      in: query
      name: include
      description: Comma-separated related data to include (aliases, members_summary)
      schema: { type: string }
    Role:
      in: query
      name: role
      schema:
        type: string
        enum: [DEAN, VICE_DEAN, CHAIR, SECRETARY, DIRECTOR, LECTURER, STAFF, ADMIN, RESEARCHER]
    Cursor:
      in: query
      name: cursor
      schema: { type: string }
    Limit:
      in: query
      name: limit
      schema: { type: integer, minimum: 1, maximum: 1000, default: 100 }
    Entity:
      in: query
      name: entity
      schema: { type: string, enum: [unit, membership, alias] }
    Op:
      in: query
      name: op
      schema: { type: string, enum: [INSERT, UPDATE, DELETE, MOVE, MERGE, DEACTIVATE] }
  schemas:
    Error:
      type: object
      required: [title, detail]
      properties:
        type: { type: string, format: uri }
        title: { type: string }
        detail: { type: string }
        instance: { type: string }
        errors:
          type: array
          items:
            type: object
            properties:
              field: { type: string }
              message: { type: string }
    Unit:
      type: object
      required: [id, code, name, slug, type, status, valid_from]
      properties:
        id: { type: string, format: uuid }
        code: { type: string }
        name: { type: string }
        short_name: { type: string, nullable: true }
        slug: { type: string }
        type:
          type: string
          enum: [UNIVERSITY, RECTORATE, FACULTY, SCHOOL, DEPARTMENT, PROGRAM, CENTER, INSTITUTE, UPT, LAB, BAGIAN, SUBBAG]
        status:
          type: string
          enum: [ACTIVE, INACTIVE, MERGED, ARCHIVED]
        parent_id: { type: string, format: uuid, nullable: true }
        contacts: { type: object, additionalProperties: true }
        address: { type: string, nullable: true }
        metadata: { type: object, additionalProperties: true }
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
        children_count: { type: integer, minimum: 0 }
        created_at: { type: string, format: date-time }
        updated_at: { type: string, format: date-time }
        links:
          type: object
          properties:
            self: { type: string }
            children: { type: string }
        relationships:
          type: object
          properties:
            parent:
              type: object
              properties:
                id: { type: string, format: uuid }
                name: { type: string }
                type: { type: string }
    UnitCreate:
      type: object
      required: [code, name, slug, type, parent_id]
      properties:
        code: { type: string }
        name: { type: string }
        short_name: { type: string }
        slug: { type: string }
        type:
          type: string
          enum: [UNIVERSITY, RECTORATE, FACULTY, SCHOOL, DEPARTMENT, PROGRAM, CENTER, INSTITUTE, UPT, LAB, BAGIAN, SUBBAG]
        parent_id: { type: string, format: uuid, nullable: true }
        status: { type: string, enum: [ACTIVE, INACTIVE, MERGED, ARCHIVED], default: ACTIVE }
        contacts: { type: object, additionalProperties: true }
        address: { type: string }
        metadata: { type: object, additionalProperties: true }
        valid_from: { type: string, format: date }
    UnitUpdate:
      type: object
      properties:
        code: { type: string }
        name: { type: string }
        short_name: { type: string }
        slug: { type: string }
        status: { type: string, enum: [ACTIVE, INACTIVE, MERGED, ARCHIVED] }
        parent_id: { type: string, format: uuid, nullable: true }
        contacts: { type: object, additionalProperties: true }
        address: { type: string }
        metadata: { type: object, additionalProperties: true }
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
        aliases:
          type: array
          items:
            $ref: '#/components/schemas/UnitAliasCreate'
        reason: { type: string }
    UnitAlias:
      type: object
      required: [id, unit_id, alias, kind, valid_from]
      properties:
        id: { type: string, format: uuid }
        unit_id: { type: string, format: uuid }
        alias: { type: string }
        kind: { type: string, enum: [FORMER_NAME, AKA, PREVIOUS_CODE, ACRONYM] }
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
    UnitAliasCreate:
      type: object
      required: [alias]
      properties:
        alias: { type: string }
        kind: { type: string, enum: [FORMER_NAME, AKA, PREVIOUS_CODE, ACRONYM], default: AKA }
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
    Membership:
      type: object
      required: [id, unit_id, person_id, role, valid_from]
      properties:
        id: { type: string, format: uuid }
        unit_id: { type: string, format: uuid }
        person_id: { type: string }
        role:
          type: string
          enum: [DEAN, VICE_DEAN, CHAIR, SECRETARY, DIRECTOR, LECTURER, STAFF, ADMIN, RESEARCHER]
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
        attributes: { type: object, additionalProperties: true }
        created_at: { type: string, format: date-time }
        updated_at: { type: string, format: date-time }
    MembershipCreate:
      type: object
      required: [person_id, role, valid_from]
      properties:
        person_id: { type: string }
        role:
          type: string
          enum: [DEAN, VICE_DEAN, CHAIR, SECRETARY, DIRECTOR, LECTURER, STAFF, ADMIN, RESEARCHER]
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
        attributes: { type: object, additionalProperties: true }
    MembershipUpdate:
      type: object
      properties:
        role:
          type: string
          enum: [DEAN, VICE_DEAN, CHAIR, SECRETARY, DIRECTOR, LECTURER, STAFF, ADMIN, RESEARCHER]
        valid_from: { type: string, format: date }
        valid_to: { type: string, format: date, nullable: true }
        attributes: { type: object, additionalProperties: true }
    WebhookSubscription:
      type: object
      required: [id, event_key, target_url, is_active]
      properties:
        id: { type: string, format: uuid }
        event_key: { type: string }
        target_url: { type: string, format: uri }
        is_active: { type: boolean }
        created_at: { type: string, format: date-time }
        updated_at: { type: string, format: date-time }
    WebhookCreate:
      type: object
      required: [event_key, target_url, secret]
      properties:
        event_key: { type: string }
        target_url: { type: string, format: uri }
        secret: { type: string }
    ChangeEvent:
      type: object
      required: [seq, entity, op, id, at]
      properties:
        seq: { type: integer }
        entity: { type: string, enum: [unit, membership, alias] }
        op: { type: string, enum: [INSERT, UPDATE, DELETE, MOVE, MERGE, DEACTIVATE] }
        id: { type: string }
        at: { type: string, format: date-time }
        actor_id: { type: string }
        resource: { type: object, additionalProperties: true }
  responses:
    NotFound:
      description: Resource not found
      content:
        application/json:
          schema: { $ref: '#/components/schemas/Error' }
    Conflict:
      description: Conflict (e.g., duplicate code overlap)
      content:
        application/json:
          schema: { $ref: '#/components/schemas/Error' }
    ValidationFailed:
      description: Validation failed
      content:
        application/json:
          schema: { $ref: '#/components/schemas/Error' }
paths:
  /units:
    get:
      tags: [Units]
      summary: List units
      operationId: listUnits
      security: [{ oauth2: [units.read] }]
      parameters:
        - $ref: '#/components/parameters/Type'
        - $ref: '#/components/parameters/Status'
        - $ref: '#/components/parameters/ParentId'
        - in: query
          name: q
          schema: { type: string }
        - $ref: '#/components/parameters/Level'
        - $ref: '#/components/parameters/Code'
        - $ref: '#/components/parameters/ValidAt'
        - $ref: '#/components/parameters/UpdatedSince'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/PerPage'
        - $ref: '#/components/parameters/Sort'
      responses:
        '200':
          description: OK
          headers:
            ETag:
              description: ETag of the collection snapshot
              schema: { type: string }
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items: { $ref: '#/components/schemas/Unit' }
                  meta:
                    type: object
                    properties:
                      page: { type: integer }
                      per_page: { type: integer }
                      total: { type: integer }
                  links:
                    type: object
                    properties:
                      self: { type: string }
                      next: { type: string, nullable: true }
    post:
      tags: [Units]
      summary: Create unit
      operationId: createUnit
      security: [{ oauth2: [units.write] }]
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/UnitCreate' }
      responses:
        '201':
          description: Created
          headers:
            Location:
              description: URL of the created resource
              schema: { type: string }
          content:
            application/json:
              schema:
                type: object
                properties:
                  data: { $ref: '#/components/schemas/Unit' }
        '400': { $ref: '#/components/responses/ValidationFailed' }
        '409': { $ref: '#/components/responses/Conflict' }
  /units/lookup:
    get:
      tags: [Units]
      summary: Lookup unit by code/slug/alias
      operationId: lookupUnit
      security: [{ oauth2: [units.read] }]
      parameters:
        - $ref: '#/components/parameters/Code'
        - $ref: '#/components/parameters/Slug'
        - $ref: '#/components/parameters/Alias'
        - $ref: '#/components/parameters/ValidAt'
        - $ref: '#/components/parameters/All'
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                oneOf:
                  - type: object
                    properties: { data: { $ref: '#/components/schemas/Unit' } }
                  - type: object
                    properties:
                      data:
                        type: array
                        items: { $ref: '#/components/schemas/Unit' }
        '404': { $ref: '#/components/responses/NotFound' }
  /units/{id}:
    get:
      tags: [Units]
      summary: Get unit detail
      operationId: getUnit
      security: [{ oauth2: [units.read] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
        - $ref: '#/components/parameters/Include'
        - $ref: '#/components/parameters/ValidAt'
      responses:
        '200':
          description: OK
          headers:
            ETag: { description: Current resource ETag, schema: { type: string } }
          content:
            application/json:
              schema:
                type: object
                properties: { data: { $ref: '#/components/schemas/Unit' } }
        '404': { $ref: '#/components/responses/NotFound' }
    patch:
      tags: [Units]
      summary: Update unit (partial)
      operationId: updateUnit
      security: [{ oauth2: [units.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
        - in: header
          name: If-Match
          description: ETag for optimistic concurrency control
          schema: { type: string }
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/UnitUpdate' }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties: { data: { $ref: '#/components/schemas/Unit' } }
        '412':
          description: Precondition Failed (ETag mismatch)
          content:
            application/json:
              schema: { $ref: '#/components/schemas/Error' }
        '422': { $ref: '#/components/responses/ValidationFailed' }
  /units/{id}/children:
    get:
      tags: [Units]
      summary: List direct children
      operationId: listChildren
      security: [{ oauth2: [units.read] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
        - $ref: '#/components/parameters/Status'
        - $ref: '#/components/parameters/Type'
        - $ref: '#/components/parameters/ValidAt'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/PerPage'
        - $ref: '#/components/parameters/Sort'
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items: { $ref: '#/components/schemas/Unit' }
                  meta:
                    type: object
                    properties:
                      page: { type: integer }
                      per_page: { type: integer }
                      total: { type: integer }
  /units/{id}/tree:
    get:
      tags: [Units]
      summary: Get subtree
      operationId: getTree
      security: [{ oauth2: [units.read] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
        - $ref: '#/components/parameters/Depth'
        - $ref: '#/components/parameters/ValidAt'
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: object
                    description: Root node with nested children
                    properties:
                      id: { type: string }
                      name: { type: string }
                      type: { type: string }
                      children:
                        type: array
                        items:
                          $ref: '#/paths/~1units~1%7Bid%7D~1tree/get/responses/200/content/application~1json/schema/properties/data/properties/children/items'
                  # Self-referential via JSON pointer to the same structure
                required: [data]
  /units/{id}/ancestors:
    get:
      tags: [Units]
      summary: Get ancestors to root
      operationId: getAncestors
      security: [{ oauth2: [units.read] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
        - $ref: '#/components/parameters/ValidAt'
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items:
                      type: object
                      properties:
                        id: { type: string }
                        name: { type: string }
                        type: { type: string }
                        depth: { type: integer }
  /units/{id}/deactivate:
    post:
      tags: [Units]
      summary: Deactivate a unit
      operationId: deactivateUnit
      security: [{ oauth2: [units.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [valid_to]
              properties:
                valid_to: { type: string, format: date }
                reason: { type: string }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties: { data: { $ref: '#/components/schemas/Unit' } }
  /units/{id}/move:
    post:
      tags: [Units]
      summary: Move (reparent) a unit
      operationId: moveUnit
      security: [{ oauth2: [units.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [new_parent_id, valid_from]
              properties:
                new_parent_id: { type: string, format: uuid }
                valid_from: { type: string, format: date }
                reason: { type: string }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: object
                    properties:
                      id: { type: string }
                      parent_id: { type: string }
                      moved_at: { type: string, format: date }
                      status: { type: string }
        '409': { $ref: '#/components/responses/Conflict' }
  /units/{id}/merge:
    post:
      tags: [Units]
      summary: Merge this unit into another
      operationId: mergeUnit
      security: [{ oauth2: [units.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [target_unit_id, valid_from]
              properties:
                target_unit_id: { type: string, format: uuid }
                valid_from: { type: string, format: date }
                preserve_aliases: { type: boolean, default: true }
                reason: { type: string }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: object
                    properties:
                      source:
                        type: object
                        properties:
                          id: { type: string }
                          status: { type: string }
                          valid_to: { type: string, format: date }
                      target:
                        type: object
                        properties:
                          id: { type: string }
                          aliases_added:
                            type: array
                            items: { type: string }
  /units/{id}/members:
    get:
      tags: [Memberships]
      summary: List unit members
      operationId: listUnitMembers
      security: [{ oauth2: [units.read] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
        - $ref: '#/components/parameters/Role'
        - $ref: '#/components/parameters/ValidAt'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/PerPage'
        - $ref: '#/components/parameters/Sort'
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items: { $ref: '#/components/schemas/Membership' }
                  meta:
                    type: object
                    properties:
                      page: { type: integer }
                      per_page: { type: integer }
                      total: { type: integer }
    post:
      tags: [Memberships]
      summary: Add member to unit
      operationId: addMember
      security: [{ oauth2: [memberships.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/MembershipCreate' }
      responses:
        '201':
          description: Created
          content:
            application/json:
              schema:
                type: object
                properties: { data: { $ref: '#/components/schemas/Membership' } }
        '409': { $ref: '#/components/responses/Conflict' }
  /memberships/{id}:
    patch:
      tags: [Memberships]
      summary: Update membership
      operationId: updateMembership
      security: [{ oauth2: [memberships.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/MembershipUpdate' }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties: { data: { $ref: '#/components/schemas/Membership' } }
    delete:
      tags: [Memberships]
      summary: Delete/End membership
      operationId: deleteMembership
      security: [{ oauth2: [memberships.write] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      responses:
        '204':
          description: No Content
  /changes:
    get:
      tags: [Changes]
      summary: Change feed (CDC)
      operationId: changeFeed
      security: [{ oauth2: [units.read] }]
      parameters:
        - $ref: '#/components/parameters/Cursor'
        - $ref: '#/components/parameters/Limit'
        - $ref: '#/components/parameters/Entity'
        - $ref: '#/components/parameters/Op'
        - in: query
          name: since
          schema: { type: string, format: date-time }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items: { $ref: '#/components/schemas/ChangeEvent' }
                  cursor_next: { type: string }
                  links:
                    type: object
                    properties:
                      self: { type: string }
                      next: { type: string }
  /webhooks:
    get:
      tags: [Webhooks]
      summary: List webhook subscriptions
      operationId: listWebhooks
      security: [{ oauth2: [hooks.manage] }]
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items: { $ref: '#/components/schemas/WebhookSubscription' }
    post:
      tags: [Webhooks]
      summary: Create webhook subscription
      operationId: createWebhook
      security: [{ oauth2: [hooks.manage] }]
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/WebhookCreate' }
      responses:
        '201':
          description: Created
          content:
            application/json:
              schema:
                type: object
                properties:
                  data: { $ref: '#/components/schemas/WebhookSubscription' }
  /webhooks/{id}:
    delete:
      tags: [Webhooks]
      summary: Delete webhook subscription
      operationId: deleteWebhook
      security: [{ oauth2: [hooks.manage] }]
      parameters:
        - in: path
          name: id
          required: true
          schema: { type: string, format: uuid }
      responses:
        '204':
          description: No Content
"""

import json, os, textwrap

# Build a Postman Collection (v2.1)
collection = {
    "info": {
        "name": "University Units API v1",
        "_postman_id": "b51a3a0b-4d74-4b8b-9a20-5b1b9a6b8aa1",
        "description": "Postman collection for the University Units & Subunits API (v1).",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "auth": {
        "type": "bearer",
        "bearer": [{"key": "token", "type": "string", "value": "{{token}}"}]
    },
    "variable": [
        {"key": "baseUrl", "value": "https://api.univ.ac.id/v1"},
        {"key": "token", "value": ""}
    ],
    "item": []
}

def mk_item(name, method, path, desc="", params=None, body=None, headers=None, auth=None):
    # Build a Postman request item.
    url = {
        "raw": "{{baseUrl}}" + path + (("?" + "&".join([f"{k}={v}" for k, v in (params or {}).items()])) if params else ""),
        "host": ["{{baseUrl}}"],
        "path": [p for p in path.split("/") if p],
        "query": [{"key": k, "value": v} for k, v in (params or {}).items()]
    }
    item = {
        "name": f"{method} {path}",
        "request": {
            "method": method,
            "header": [{"key": "Content-Type", "value": "application/json"}] + (headers or []),
            "url": url,
            "description": desc
        }
    }
    if body is not None:
        item["request"]["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, indent=2)
        }
    if auth:
        item["request"]["auth"] = auth
    return item

# Units folder
units_folder = {"name": "Units", "item": []}
units_folder["item"].append(mk_item("List Units", "GET", "/units",
    params={"page": "1", "per_page": "25"}))
units_folder["item"].append(mk_item("Lookup Unit", "GET", "/units/lookup",
    params={"code": "FTI"}))
units_folder["item"].append(mk_item("Get Unit", "GET", "/units/:id"))
units_folder["item"].append(mk_item("Create Unit", "POST", "/units", body={
    "code": "FTI",
    "name": "Fakultas Teknologi Informasi",
    "short_name": "FTI",
    "slug": "fakultas-teknologi-informasi",
    "type": "FACULTY",
    "parent_id": "11111111-1111-1111-1111-111111111111",
    "status": "ACTIVE",
    "contacts": {"email": "fti@univ.ac.id"},
    "address": "Jl. Kampus No. 1",
    "metadata": {"akreditasi": "A"},
    "valid_from": "2008-01-01"
}))
units_folder["item"].append(mk_item("Update Unit (PATCH)", "PATCH", "/units/:id",
    headers=[{"key": "If-Match", "value": "W/\"etag-value\""}],
    body={"name": "Fakultas Teknologi Informasi & Komunikasi", "aliases": [{"alias": "Fak. TIK", "kind": "AKA"}]}
))
units_folder["item"].append(mk_item("List Children", "GET", "/units/:id/children"))
units_folder["item"].append(mk_item("Get Tree", "GET", "/units/:id/tree", params={"depth": "2"}))
units_folder["item"].append(mk_item("Get Ancestors", "GET", "/units/:id/ancestors"))
units_folder["item"].append(mk_item("Deactivate Unit", "POST", "/units/:id/deactivate", body={"valid_to": "2025-12-31", "reason": "Restrukturisasi"}))
units_folder["item"].append(mk_item("Move Unit", "POST", "/units/:id/move", body={"new_parent_id": "aaaa-bbbb-cccc-dddd-eeeeffff0000", "valid_from": "2025-01-01", "reason": "Penyelarasan organisasi"}))
units_folder["item"].append(mk_item("Merge Unit", "POST", "/units/:id/merge", body={"target_unit_id": "zzzz-yyyy-xxxx-wwww-vvvvuuuutttt", "valid_from": "2025-07-01", "preserve_aliases": True, "reason": "Penggabungan unit sejenis"}))

# Memberships folder
members_folder = {"name": "Memberships", "item": []}
members_folder["item"].append(mk_item("List Unit Members", "GET", "/units/:id/members"))
members_folder["item"].append(mk_item("Add Member", "POST", "/units/:id/members", body={"person_id": "p1-uuid", "role": "LECTURER", "valid_from": "2024-02-01"}))
members_folder["item"].append(mk_item("Update Membership", "PATCH", "/memberships/:id", body={"role": "SECRETARY", "valid_to": "2025-06-30"}))
members_folder["item"].append(mk_item("Delete Membership", "DELETE", "/memberships/:id"))

# Changes folder
changes_folder = {"name": "Changes", "item": []}
changes_folder["item"].append(mk_item("Change Feed", "GET", "/changes", params={"limit": "100"}))

# Webhooks folder
hooks_folder = {"name": "Webhooks", "item": []}
hooks_folder["item"].append(mk_item("List Webhooks", "GET", "/webhooks"))
hooks_folder["item"].append(mk_item("Create Webhook", "POST", "/webhooks", body={"event_key": "UNIT.CREATED", "target_url": "https://lms.example/hook", "secret": "replace-me"}))
hooks_folder["item"].append(mk_item("Delete Webhook", "DELETE", "/webhooks/:id"))

collection["item"] = [units_folder, members_folder, changes_folder, hooks_folder]

# Save files
openapi_path = "./openapi-units-v1.yaml"
postman_path = "./postman-collection-units-v1.json"

with open(openapi_path, "w", encoding="utf-8") as f:
    f.write(openapi_yaml)

with open(postman_path, "w", encoding="utf-8") as f:
    json.dump(collection, f, indent=2)

(openapi_path, postman_path)
