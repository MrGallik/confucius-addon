"""
Home Assistant Dashboard Service.
Handles dashboard management via WebSocket API.
"""

from typing import Dict, Optional, List, Any


class DashboardService:
    """Service for managing Home Assistant Lovelace dashboards"""

    # Common card types for validation hints
    COMMON_CARD_TYPES = [
        'entities', 'entity', 'button', 'gauge', 'history-graph',
        'light', 'media-control', 'picture', 'picture-entity',
        'picture-elements', 'plant-status', 'sensor', 'thermostat',
        'weather-forecast', 'alarm-panel', 'calendar', 'area',
        'tile', 'statistics-graph', 'energy-date-selection',
        'horizontal-stack', 'vertical-stack', 'grid', 'conditional',
        'markdown', 'map', 'logbook', 'glance', 'iframe'
    ]

    def __init__(self, rest_client):
        self.rest_client = rest_client

    # ==================== Helper Methods ====================

    def _normalize_url_path(self, url_path: Optional[str]) -> Optional[str]:
        """
        Normalize url_path for default dashboard handling.

        The default dashboard in Home Assistant is identified by url_path=None,
        but AI models often pass "lovelace" or "default" thinking those are valid identifiers.
        This method normalizes those values to None.

        Args:
            url_path: Dashboard URL path from tool arguments

        Returns:
            None for default dashboard, or the original url_path for custom dashboards
        """
        if url_path is None:
            return None

        # Normalize strings that refer to the default dashboard
        normalized = url_path.lower().strip()
        if normalized in ('lovelace', 'default', 'home', ''):
            return None

        return url_path

    def _get_dashboard_config(self, url_path: Optional[str]) -> Dict:
        """
        Get dashboard config, handling the case where dashboard exists but has no config yet.

        Args:
            url_path: Dashboard URL path (already normalized)

        Returns:
            dict: {"success": True, "config": {...}, "is_new": bool} or {"success": False, "error": "..."}
        """
        config_result = self.rest_client.get_dashboard_config_ws(url_path)

        if not config_result.get("success"):
            error_msg = config_result.get("error", "").lower()
            # Handle newly created dashboards that have no config yet
            if "no config found" in error_msg or "config_not_found" in error_msg:
                return {
                    "success": True,
                    "config": {"views": []},
                    "is_new": True
                }
            return config_result

        return {
            "success": True,
            "config": config_result.get("config", {}),
            "is_new": False
        }

    # ==================== Dashboard Operations ====================

    def list_dashboards(self) -> Dict:
        """
        List all Lovelace dashboards.

        Returns:
            dict: {"success": True, "dashboards": [...]} or {"success": False, "error": "..."}
        """
        try:
            result = self.rest_client.list_dashboards_ws()
            if result.get("success"):
                dashboards = result.get("dashboards", [])
                # Format dashboard info for readability
                formatted = []
                for dash in dashboards:
                    formatted.append({
                        "id": dash.get("id"),
                        "url_path": dash.get("url_path"),
                        "title": dash.get("title"),
                        "icon": dash.get("icon"),
                        "require_admin": dash.get("require_admin", False),
                        "show_in_sidebar": dash.get("show_in_sidebar", True),
                        "mode": dash.get("mode", "storage")
                    })
                return {
                    "success": True,
                    "dashboards": formatted,
                    "total_found": len(formatted),
                    "message": "Note: The default 'lovelace' dashboard is not listed here but is always available."
                }
            return result
        except Exception as e:
            return {"success": False, "error": f"Failed to list dashboards: {str(e)}"}

    def get_dashboard_config(self, url_path: Optional[str] = None) -> Dict:
        """
        Get full dashboard configuration including views and cards.

        Args:
            url_path: Dashboard URL path (None for default/lovelace dashboard)

        Returns:
            dict: {"success": True, "config": {...}} or {"success": False, "error": "..."}
        """
        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Use helper that handles new dashboards with no config
            result = self._get_dashboard_config(url_path)
            if result.get("success"):
                config = result.get("config", {})
                views = config.get("views", [])
                is_new = result.get("is_new", False)

                # Add summary info
                response = {
                    "success": True,
                    "url_path": url_path or "lovelace (default)",
                    "config": config,
                    "summary": {
                        "title": config.get("title", ""),
                        "views_count": len(views),
                        "views": [
                            {
                                "index": i,
                                "title": v.get("title", f"View {i}"),
                                "path": v.get("path"),
                                "icon": v.get("icon"),
                                "cards_count": len(v.get("cards", []))
                            }
                            for i, v in enumerate(views)
                        ]
                    }
                }
                if is_new:
                    response["message"] = "Dashboard exists but has no configuration yet. Use create_view to add views."
                return response
            return result
        except Exception as e:
            return {"success": False, "error": f"Failed to get dashboard config: {str(e)}"}

    def create_dashboard(self, url_path: str, title: str,
                         icon: Optional[str] = None,
                         require_admin: bool = False,
                         show_in_sidebar: bool = True) -> Dict:
        """
        Create a new Lovelace dashboard.

        Args:
            url_path: URL path for the dashboard (must contain hyphen)
            title: Dashboard title shown in sidebar
            icon: Optional MDI icon
            require_admin: Require admin to access
            show_in_sidebar: Show in sidebar navigation

        Returns:
            dict: {"success": True, "dashboard": {...}} or {"success": False, "error": "..."}
        """
        # Validate url_path
        error = self._validate_url_path(url_path)
        if error:
            return {"success": False, "error": error}

        try:
            result = self.rest_client.create_dashboard_ws(
                url_path=url_path,
                title=title,
                icon=icon,
                require_admin=require_admin,
                show_in_sidebar=show_in_sidebar
            )
            if result.get("success"):
                return {
                    "success": True,
                    "message": f"Dashboard '{title}' created successfully",
                    "url_path": url_path,
                    "dashboard": result.get("dashboard", {})
                }
            return result
        except Exception as e:
            return {"success": False, "error": f"Failed to create dashboard: {str(e)}"}

    def update_dashboard(self, dashboard_id: str, **kwargs) -> Dict:
        """
        Update dashboard metadata (title, icon, etc.).

        Args:
            dashboard_id: Dashboard ID to update
            **kwargs: Fields to update (title, icon, require_admin, show_in_sidebar)

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        if not dashboard_id:
            return {"success": False, "error": "dashboard_id is required"}

        # Filter allowed update fields
        allowed_fields = ['title', 'icon', 'require_admin', 'show_in_sidebar']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields and v is not None}

        if not updates:
            return {"success": False, "error": "No valid fields to update. Allowed: title, icon, require_admin, show_in_sidebar"}

        try:
            result = self.rest_client.update_dashboard_ws(dashboard_id, **updates)
            if result.get("success"):
                return {
                    "success": True,
                    "message": f"Dashboard '{dashboard_id}' updated successfully",
                    "dashboard_id": dashboard_id,
                    "updated_fields": list(updates.keys())
                }
            return result
        except Exception as e:
            return {"success": False, "error": f"Failed to update dashboard: {str(e)}"}

    def delete_dashboard(self, dashboard_id: str) -> Dict:
        """
        Delete a dashboard.

        Args:
            dashboard_id: Dashboard ID to delete

        Returns:
            dict: {"success": True} or {"success": False, "error": "..."}
        """
        if not dashboard_id:
            return {"success": False, "error": "dashboard_id is required"}

        try:
            result = self.rest_client.delete_dashboard_ws(dashboard_id)
            if result.get("success"):
                return {
                    "success": True,
                    "message": f"Dashboard '{dashboard_id}' deleted successfully",
                    "dashboard_id": dashboard_id
                }
            return result
        except Exception as e:
            return {"success": False, "error": f"Failed to delete dashboard: {str(e)}"}

    # ==================== View Operations ====================

    def create_view(self, title: str, url_path: Optional[str] = None,
                    path: Optional[str] = None,
                    icon: Optional[str] = None,
                    cards: Optional[List[Dict]] = None,
                    position: Optional[int] = None) -> Dict:
        """
        Add a view (tab) to a dashboard.

        Args:
            title: View title
            url_path: Dashboard URL path (None for default)
            path: URL path segment for the view
            icon: Optional MDI icon
            cards: Initial cards for the view
            position: Position in view list (0-indexed, None = end)

        Returns:
            dict: {"success": True, "view_index": N} or {"success": False, "error": "..."}
        """
        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Get current config (handles new dashboards with no config)
            config_result = self._get_dashboard_config(url_path)
            if not config_result.get("success"):
                return config_result

            config = config_result.get("config", {})
            views = config.get("views", [])

            # Build new view
            new_view = {"title": title}
            if path:
                new_view["path"] = path
            if icon:
                new_view["icon"] = icon
            if cards:
                new_view["cards"] = cards
            else:
                new_view["cards"] = []

            # Insert at position or append
            if position is not None and 0 <= position <= len(views):
                views.insert(position, new_view)
                view_index = position
            else:
                views.append(new_view)
                view_index = len(views) - 1

            config["views"] = views

            # Save config
            save_result = self.rest_client.save_dashboard_config_ws(config, url_path)
            if save_result.get("success"):
                return {
                    "success": True,
                    "message": f"View '{title}' created successfully",
                    "view_index": view_index,
                    "url_path": url_path or "lovelace (default)"
                }
            return save_result

        except Exception as e:
            return {"success": False, "error": f"Failed to create view: {str(e)}"}

    def update_view(self, view_index: int, url_path: Optional[str] = None, **kwargs) -> Dict:
        """
        Update a view's properties.

        Args:
            view_index: View index to update
            url_path: Dashboard URL path
            **kwargs: Properties to update (title, path, icon, theme, etc.)
        """
        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Get current config (handles new dashboards with no config)
            config_result = self._get_dashboard_config(url_path)
            if not config_result.get("success"):
                return config_result

            config = config_result.get("config", {})
            views = config.get("views", [])

            if view_index < 0 or view_index >= len(views):
                return {
                    "success": False,
                    "error": f"Invalid view_index {view_index}. Dashboard has {len(views)} views (indices 0-{len(views)-1})."
                }

            # Update view properties
            allowed_fields = ['title', 'path', 'icon', 'theme', 'background', 'visible']
            for key, value in kwargs.items():
                if key in allowed_fields and value is not None:
                    views[view_index][key] = value

            config["views"] = views

            # Save config
            save_result = self.rest_client.save_dashboard_config_ws(config, url_path)
            if save_result.get("success"):
                return {
                    "success": True,
                    "message": f"View at index {view_index} updated successfully",
                    "view_index": view_index
                }
            return save_result

        except Exception as e:
            return {"success": False, "error": f"Failed to update view: {str(e)}"}

    def delete_view(self, view_index: int, url_path: Optional[str] = None) -> Dict:
        """
        Remove a view from a dashboard.

        Args:
            view_index: View index to delete
            url_path: Dashboard URL path
        """
        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Get current config (handles new dashboards with no config)
            config_result = self._get_dashboard_config(url_path)
            if not config_result.get("success"):
                return config_result

            config = config_result.get("config", {})
            views = config.get("views", [])

            if view_index < 0 or view_index >= len(views):
                return {
                    "success": False,
                    "error": f"Invalid view_index {view_index}. Dashboard has {len(views)} views (indices 0-{len(views)-1})."
                }

            # Get view title for message
            deleted_title = views[view_index].get("title", f"View {view_index}")

            # Remove view
            views.pop(view_index)
            config["views"] = views

            # Save config
            save_result = self.rest_client.save_dashboard_config_ws(config, url_path)
            if save_result.get("success"):
                return {
                    "success": True,
                    "message": f"View '{deleted_title}' deleted successfully",
                    "deleted_view_index": view_index
                }
            return save_result

        except Exception as e:
            return {"success": False, "error": f"Failed to delete view: {str(e)}"}

    # ==================== Card Operations ====================

    def create_card(self, view_index: int, card_config: Dict,
                    url_path: Optional[str] = None,
                    position: Optional[int] = None) -> Dict:
        """
        Add a card to a view.

        Args:
            view_index: View index to add card to
            card_config: Card configuration dict (type, entity_id, etc.)
            url_path: Dashboard URL path
            position: Position in cards list (None = end)

        Returns:
            dict: {"success": True, "card_index": N} or {"success": False, "error": "..."}
        """
        # Validate card config
        error = self._validate_card_config(card_config)
        if error:
            return {"success": False, "error": error}

        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Get current config (handles new dashboards with no config)
            config_result = self._get_dashboard_config(url_path)
            if not config_result.get("success"):
                return config_result

            config = config_result.get("config", {})
            views = config.get("views", [])

            if view_index < 0 or view_index >= len(views):
                return {
                    "success": False,
                    "error": f"Invalid view_index {view_index}. Dashboard has {len(views)} views (indices 0-{len(views)-1})."
                }

            cards = views[view_index].get("cards", [])

            # Insert at position or append
            if position is not None and 0 <= position <= len(cards):
                cards.insert(position, card_config)
                card_index = position
            else:
                cards.append(card_config)
                card_index = len(cards) - 1

            views[view_index]["cards"] = cards
            config["views"] = views

            # Save config
            save_result = self.rest_client.save_dashboard_config_ws(config, url_path)
            if save_result.get("success"):
                return {
                    "success": True,
                    "message": f"Card of type '{card_config.get('type')}' created successfully",
                    "card_index": card_index,
                    "view_index": view_index
                }
            return save_result

        except Exception as e:
            return {"success": False, "error": f"Failed to create card: {str(e)}"}

    def update_card(self, view_index: int, card_index: int,
                    card_config: Dict, url_path: Optional[str] = None) -> Dict:
        """
        Update a card's configuration.

        Args:
            view_index: View index
            card_index: Card index within the view
            card_config: Complete new card configuration
            url_path: Dashboard URL path
        """
        # Validate card config
        error = self._validate_card_config(card_config)
        if error:
            return {"success": False, "error": error}

        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Get current config (handles new dashboards with no config)
            config_result = self._get_dashboard_config(url_path)
            if not config_result.get("success"):
                return config_result

            config = config_result.get("config", {})
            views = config.get("views", [])

            if view_index < 0 or view_index >= len(views):
                return {
                    "success": False,
                    "error": f"Invalid view_index {view_index}. Dashboard has {len(views)} views."
                }

            cards = views[view_index].get("cards", [])

            if card_index < 0 or card_index >= len(cards):
                return {
                    "success": False,
                    "error": f"Invalid card_index {card_index}. View has {len(cards)} cards (indices 0-{len(cards)-1})."
                }

            # Replace card
            cards[card_index] = card_config
            views[view_index]["cards"] = cards
            config["views"] = views

            # Save config
            save_result = self.rest_client.save_dashboard_config_ws(config, url_path)
            if save_result.get("success"):
                return {
                    "success": True,
                    "message": f"Card at view {view_index}, index {card_index} updated successfully",
                    "card_index": card_index,
                    "view_index": view_index
                }
            return save_result

        except Exception as e:
            return {"success": False, "error": f"Failed to update card: {str(e)}"}

    def delete_card(self, view_index: int, card_index: int,
                    url_path: Optional[str] = None) -> Dict:
        """
        Remove a card from a view.

        Args:
            view_index: View index
            card_index: Card index to delete
            url_path: Dashboard URL path
        """
        try:
            # Normalize url_path (convert "lovelace", "default" etc. to None)
            url_path = self._normalize_url_path(url_path)
            # Get current config (handles new dashboards with no config)
            config_result = self._get_dashboard_config(url_path)
            if not config_result.get("success"):
                return config_result

            config = config_result.get("config", {})
            views = config.get("views", [])

            if view_index < 0 or view_index >= len(views):
                return {
                    "success": False,
                    "error": f"Invalid view_index {view_index}. Dashboard has {len(views)} views."
                }

            cards = views[view_index].get("cards", [])

            if card_index < 0 or card_index >= len(cards):
                return {
                    "success": False,
                    "error": f"Invalid card_index {card_index}. View has {len(cards)} cards (indices 0-{len(cards)-1})."
                }

            # Get card type for message
            deleted_type = cards[card_index].get("type", "card")

            # Remove card
            cards.pop(card_index)
            views[view_index]["cards"] = cards
            config["views"] = views

            # Save config
            save_result = self.rest_client.save_dashboard_config_ws(config, url_path)
            if save_result.get("success"):
                return {
                    "success": True,
                    "message": f"Card '{deleted_type}' deleted successfully",
                    "deleted_card_index": card_index,
                    "view_index": view_index
                }
            return save_result

        except Exception as e:
            return {"success": False, "error": f"Failed to delete card: {str(e)}"}

    # ==================== Validation Helpers ====================

    def _validate_url_path(self, url_path: str) -> Optional[str]:
        """
        Validate URL path format.
        Home Assistant requires url_path to contain a hyphen.

        Returns error string if invalid, None if valid.
        """
        if not url_path:
            return "url_path is required"

        if not isinstance(url_path, str):
            return "url_path must be a string"

        # HA requires hyphen in custom dashboard URL paths
        if '-' not in url_path:
            return (
                f"url_path '{url_path}' must contain a hyphen (-). "
                "Home Assistant requires custom dashboard URLs to include a hyphen. "
                "Example: 'my-dashboard', 'tablet-view', 'admin-panel'"
            )

        # Check for invalid characters
        import re
        if not re.match(r'^[a-z0-9\-]+$', url_path):
            return "url_path should only contain lowercase letters, numbers, and hyphens"

        return None

    def _validate_card_config(self, card_config: Dict) -> Optional[str]:
        """
        Validate card configuration structure.
        Returns error string if invalid, None if valid.
        """
        if not isinstance(card_config, dict):
            return "card_config must be a dictionary/object"

        if 'type' not in card_config:
            return (
                "Card config must have a 'type' field. "
                f"Common types: {', '.join(self.COMMON_CARD_TYPES[:10])}..."
            )

        return None
