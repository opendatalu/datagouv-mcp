import niquests
from mcp.server.fastmcp import FastMCP

from helpers import datagouv_api_client
from helpers.logging import log_tool
from helpers.mcp_tool_defaults import READ_ONLY_EXTERNAL_API_TOOL


def register_get_resource_info_tool(mcp: FastMCP) -> None:
    @mcp.tool(
        title="Get resource info",
        annotations=READ_ONLY_EXTERNAL_API_TOOL,
    )
    @log_tool
    async def get_resource_info(resource_id: str) -> str:
        """
        Get detailed information about a specific resource (file).

        Returns format, size, MIME type, URL, and checks Tabular API availability.
        Helps decide whether to use query_resource_data (if Tabular API is available)
        or fetch the raw file URL directly for unsupported formats or large files.
        """
        try:
            # Get full resource data from API v2
            resource_data = await datagouv_api_client.get_resource_details(resource_id)
            resource = resource_data.get("resource", {})
            if not resource.get("id"):
                return f"Error: Resource with ID '{resource_id}' not found."

            resource_title = resource.get("title") or resource.get("name") or "Unknown"

            content_parts = [
                f"Resource Information: {resource_title}",
                "",
                f"Resource ID: {resource_id}",
            ]

            if resource.get("format"):
                content_parts.append(f"Format: {resource.get('format')}")

            if resource.get("filesize"):
                size = resource.get("filesize")
                if isinstance(size, int):
                    # Format size in human-readable format
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024 * 1024:
                        size_str = f"{size / 1024:.1f} KB"
                    elif size < 1024 * 1024 * 1024:
                        size_str = f"{size / (1024 * 1024):.1f} MB"
                    else:
                        size_str = f"{size / (1024 * 1024 * 1024):.1f} GB"
                    content_parts.append(f"Size: {size_str}")

            if resource.get("mime"):
                content_parts.append(f"MIME type: {resource.get('mime')}")

            if resource.get("type"):
                content_parts.append(f"Type: {resource.get('type')}")

            if resource.get("url"):
                content_parts.append("")
                content_parts.append(f"URL: {resource.get('url')}")

            if resource.get("description"):
                content_parts.append("")
                content_parts.append(f"Description: {resource.get('description')}")

            # Dataset information
            dataset_id = resource_data.get("dataset_id")
            if dataset_id:
                content_parts.append("")
                content_parts.append(f"Dataset ID: {dataset_id}")
                try:
                    dataset_meta = await datagouv_api_client.get_dataset_metadata(
                        str(dataset_id)
                    )
                    if dataset_meta.get("title"):
                        content_parts.append(f"Dataset: {dataset_meta.get('title')}")
                except Exception:  # noqa: BLE001, S110
                    pass

            # Tabular API availability check intentionally omitted:
            # the Tabular API is not available on data.public.lu.

            return "\n".join(content_parts)

        except niquests.HTTPError as e:
            status = e.response.status_code if e.response is not None else None
            if status is not None:
                return f"Error: HTTP {status} - {e!s}"
            return f"Error: {e!s}"
        except Exception as e:  # noqa: BLE001
            return f"Error: {e!s}"
