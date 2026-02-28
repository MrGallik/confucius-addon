"""
Dashboard tools - list, create, update, delete dashboards, views, and cards.
Implements tools for Lovelace dashboard management.
"""

from typing import Dict, Optional, Any, List


class DashboardTools:
    """Dashboard management tools"""

    def __init__(self, dashboard_service):
        self.dashboard_service = dashboard_service

    def execute(self, function_name: str, arguments: dict) -> dict:
        """Route to appropriate method based on function name."""
        method_map = {
            # Dashboard operations
            "list_dashboards": self.list_dashboards,
            "get_dashboard_config": self.get_dashboard_config,
            "create_dashboard": self.create_dashboard,
            "update_dashboard": self.update_dashboard,
            "delete_dashboard": self.delete_dashboard,
            # View operations
            "create_view": self.create_view,
            "update_view": self.update_view,
            "delete_view": self.delete_view,
            # Card operations
            "create_card": self.create_card,
            "update_card": self.update_card,
            "delete_card": self.delete_card,
        }

        if function_name in method_map:
            try:
                return method_map[function_name](**arguments)
            except TypeError as e:
                return {
                    "success": False,
                    "error": f"Invalid arguments for {function_name}: {str(e)}"
                }
        return {"success": False, "error": f"Unknown function: {function_name}"}

    # ==================== Pre-validation Helpers ====================

    def _validate_card_has_type(self, card_config: Dict) -> Optional[dict]:
        """
        Check that card config has required 'type' field.
        Returns error dict if invalid, None if valid.
        """
        if not isinstance(card_config, dict):
            return {
                "success": False,
                "error": "card_config must be a dictionary/object, not a " + type(card_config).__name__
            }
        if 'type' not in card_config:
            return {
                "success": False,
                "error": (
                    "Card config must have a 'type' field. "
                    "Common types: entities, button, gauge, light, history-graph, thermostat, tile, markdown. "
                    "Example: {\"type\": \"entities\", \"entities\": [\"light.living_room\"]}"
                )
            }
        return None

    # ==================== Dashboard Operations ====================

    def list_dashboards(self) -> dict:
        """List all Lovelace dashboards."""
        return self.dashboard_service.list_dashboards()

    def get_dashboard_config(self, url_path: Optional[str] = None) -> dict:
        """Get dashboard configuration including views and cards."""
        return self.dashboard_service.get_dashboard_config(url_path)

    def create_dashboard(self, url_path: str, title: str,
                         icon: Optional[str] = None,
                         require_admin: bool = False,
                         show_in_sidebar: bool = True) -> dict:
        """Create a new Lovelace dashboard."""
        return self.dashboard_service.create_dashboard(
            url_path=url_path,
            title=title,
            icon=icon,
            require_admin=require_admin,
            show_in_sidebar=show_in_sidebar
        )

    def update_dashboard(self, dashboard_id: str,
                         title: Optional[str] = None,
                         icon: Optional[str] = None,
                         require_admin: Optional[bool] = None,
                         show_in_sidebar: Optional[bool] = None) -> dict:
        """Update dashboard metadata."""
        return self.dashboard_service.update_dashboard(
            dashboard_id=dashboard_id,
            title=title,
            icon=icon,
            require_admin=require_admin,
            show_in_sidebar=show_in_sidebar
        )

    def delete_dashboard(self, dashboard_id: str) -> dict:
        """Delete a dashboard."""
        return self.dashboard_service.delete_dashboard(dashboard_id)

    # ==================== View Operations ====================

    def create_view(self, title: str,
                    url_path: Optional[str] = None,
                    path: Optional[str] = None,
                    icon: Optional[str] = None,
                    cards: Optional[List[Dict]] = None,
                    position: Optional[int] = None) -> dict:
        """Add a view (tab) to a dashboard."""
        return self.dashboard_service.create_view(
            title=title,
            url_path=url_path,
            path=path,
            icon=icon,
            cards=cards,
            position=position
        )

    def update_view(self, view_index: int,
                    url_path: Optional[str] = None,
                    title: Optional[str] = None,
                    path: Optional[str] = None,
                    icon: Optional[str] = None) -> dict:
        """Update a view's properties."""
        return self.dashboard_service.update_view(
            view_index=view_index,
            url_path=url_path,
            title=title,
            path=path,
            icon=icon
        )

    def delete_view(self, view_index: int,
                    url_path: Optional[str] = None) -> dict:
        """Remove a view from a dashboard."""
        return self.dashboard_service.delete_view(
            view_index=view_index,
            url_path=url_path
        )

    # ==================== Card Operations ====================

    def create_card(self, view_index: int, card_config: Dict,
                    url_path: Optional[str] = None,
                    position: Optional[int] = None) -> dict:
        """Add a card to a view with pre-validation."""
        # Pre-validate card config
        error = self._validate_card_has_type(card_config)
        if error:
            return error

        return self.dashboard_service.create_card(
            view_index=view_index,
            card_config=card_config,
            url_path=url_path,
            position=position
        )

    def update_card(self, view_index: int, card_index: int,
                    card_config: Dict,
                    url_path: Optional[str] = None) -> dict:
        """Update a card's configuration with pre-validation."""
        # Pre-validate card config
        error = self._validate_card_has_type(card_config)
        if error:
            return error

        return self.dashboard_service.update_card(
            view_index=view_index,
            card_index=card_index,
            card_config=card_config,
            url_path=url_path
        )

    def delete_card(self, view_index: int, card_index: int,
                    url_path: Optional[str] = None) -> dict:
        """Remove a card from a view."""
        return self.dashboard_service.delete_card(
            view_index=view_index,
            card_index=card_index,
            url_path=url_path
        )
