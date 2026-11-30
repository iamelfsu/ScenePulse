import json
import argparse
import psycopg
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Confirm
from models import Asset, SceneHealth, SceneStore
from repository import SceneRepository

console = Console()


def render_progress_bar(used: int, budget: int, width: int = 20) -> str:
    ratio = min(used / budget, 1.0)
    filled = int(ratio * width)
    bar ="█" * filled + "░" * (width - filled)
    color = "green" if ratio < 0.8 else ("yellow" if ratio <= 1.0 else "red")
    return f"[{color}][{bar}] {used} / {budget} MB ({(used/budget) * 100:.1f}%)[/{color}]"

def cmd_list(repo: SceneStore):

    scenes = repo.get_all_scenes()
    table = Table(title=" ScenePulse -Game Map Memory Overview", border_style = "cyan")
    table.add_column("ID", justify="center", style="bold")
    table.add_column("Scene Name", style="bold white")
    table.add_column("Assets", justify="center")
    table.add_column("Status", justify="center")
    table.add_column("Memory Usage")

    for s in scenes: 
        status_color = (
            "green" if s.status == SceneHealth.HEALTHY
            else ("yellow" if s.status == SceneHealth.WARNING else "red")
        )
        
        table.add_row(
            str(s.id),
            s.name,
            str(len(s.assets)),
            f"[{status_color}]{s.status.value}[/{status_color}]",
            render_progress_bar(s.used_mb, s.budget_mb),
        )
    console.print(table)

def cmd_inspect(repo: SceneStore, scene_id: int):

    if scene_id <= 0:
        console.print("[bold red]Invalid Input: Scene ID must be a positive integer.[/bold red]")
        return
    
    scene = repo.get_scene_by_id(scene_id)
    if scene is None:
        console.print(f"[bold red]Error: Scene with ID{scene_id} not found![/bold red]")
        return

    table = Table(title=f" Scene Details: {scene.name} (ID: {scene.id})", border_style="blue")
    table.add_column("Asset ID", justify="center")
    table.add_column("Asset Name", style="bold")
    table.add_column("Size", justify="right")
    table.add_column("Compressed", justify="center")
    table.add_column("Technical Specs (JSONB)", style="dim")

    for a in scene.assets: 
        comp_badge = "[green]Yes[/green]" if a.is_compressed else "[yellow]No[/yellow]"
        table.add_row(
            str(a.id),
            a.name,
            f"{a.size_mb} MB",
            comp_badge,
            json.dumps(a.specs),
        )

    console.print(table)
    console.print(f"Total Memory: {render_progress_bar(scene.used_mb, scene.budget_mb)}\n")

def cmd_add_asset(repo: SceneStore, scene_id: int, name: str, size_mb: int, category: str, res: str):

    clean_name = name.strip()

    if scene_id <= 0:
        console.print("[bold red]Invalid Input: Scene ID must be positive.[/bold red]")
        return
    if not clean_name:
        console.print("[bold red]Invalid Input: Asset name cannot be empty.[/bold red]")
        return
    if size_mb <=0:
        console.print("[bold red]Invalid Input: Asset size (--mb) must be greater than 0.[/bold red]")
        return
    
    scene = repo.get_scene_by_id(scene_id)
    if scene is None:
        console.print(f"[bold red]Error: Scene with ID={scene_id} not found![/bold red]")
        return

    overflow = scene.check_overflow(size_mb)
    is_compressed = False
    final_size = size_mb

    if overflow > 0:
        alert_msg = (
            f"[bold yellow] MEMORY BUDGET EXCEEDED![/bold yellow]\n\n"
            f"Target Scene: [bold]{scene.name}[/bold] (Current: {scene.used_mb} MB / Limit: {scene.budget_mb} MB)\n"
            f"Incoming Asset: [bold]{clean_name}[/bold]({size_mb} MB)\n"
            f"Overflow Amount: [bold red]+{overflow} MB[/bold red]"
        )
        console.print(Panel(alert_msg, title=" ALERT: VRAM GUARD", border_style="bold red"))

        compressed_size = max(1, size_mb // 2)
        if Confirm.ask(
            f"[bold cyan]Next Step:[/bold cyan] Compress '{clean_name}' textures to "
            f"[bold green]{compressed_size} MB[/bold green] and add to scene?"
        ):
            final_size= compressed_size
            is_compressed = True
        else:
            console.print("[bold red] Action aborted. No changes saved to database (ROLLBACK).[/bold red]")
            return

    new_asset = Asset(
        id=None,
        scene_id=scene_id,
        name=clean_name,
        size_mb=final_size,
        is_compressed=is_compressed,
        specs={"category": category.strip(), "resolution": res.strip(), "compressed": is_compressed},
    )

    try: 
        new_id = repo.add_asset(new_asset)
        console.print(
            f"\n[bold green] Success![/bold green] '{clean_name}' (ID: {new_id}) "
            f"saved as [bold]{final_size} MB[/bold] in '{scene.name}'."
        )
        cmd_inspect(repo, scene_id)

    except psycopg.errors.UniqueViolation:
        console.print(
            f"[bold red] Duplicate Blocked:[/bold red] An asset named '{clean_name}' "
            f"already exists in '{scene.name}' (Transaction rolled back)."
        )
    except psycopg.Error as e:
        console.print(f"[bold red]Database Error (Transaction rolled back):[/bold red] {e}")

def cmd_compress(repo: SceneStore, asset_id: int):

    if asset_id <= 0:
        console.print("[bold red]Invalid Input: Asset ID must be positive.[/bold red]")
        return
    
    asset = repo.get_asset_by_id(asset_id)
    if asset is None:
        console.print(f"[bold red]Error: Asset with ID={asset_id} not found![/bold red]")
        return
    if asset.is_compressed:
        console.print(f"[yellow]Notice: '{asset.name}' is already compressed ({asset.size_mb} MB).[/yellow]")
        return

    new_size = asset.calculate_compressed_size()
    if repo.compress_asset(asset_id, new_size):
        console.print(
            f"[bold green] Compressed![/bold green] '{asset.name}' reduced from "
            f"{asset.size_mb} MB -> [bold]{new_size} MB[/bold]."
        )
        cmd_inspect(repo, asset.scene_id)

def cmd_move_asset(repo: SceneStore, asset_id: int, target_scene_id: int):

    if asset_id <=0 or target_scene_id <= 0:
        console.print("[bold red]Invalid Input: IDs must be positive integers.[/bold red]")
        return
    
    asset = repo.get_asset_by_id(asset_id)
    if asset is None:
        console.print(f"[bold red]Error: Asset with ID={asset_id} not found![/bold red]")
        return

    target_scene = repo.get_scene_by_id(target_scene_id)
    if target_scene is None:
        console.print(f"[bold red]Error: Target scene ID={target_scene_id} not found![/bold red]")
        return

    if asset.scene_id == target_scene_id:
        console.print("[yellow]Asset is already in that scene.[/yellow]")
        return

    overflow = target_scene.check_overflow(asset.size_mb)
    if overflow > 0:
        alert_msg = (
            f"[bold yellow] TRANSFER BLOCKED - BUDGET EXCEEDED![/bold yellow]\n\n"
            f"Cannot move [bold]{asset.name}[/bold] ({asset.size_mb} MB) to [bold]{target_scene.name}[/bold].\n"
            f"Target Remanining Budget: {target_scene.remaining_mb} MB (Overflow: +{overflow} MB)"
        )
        console.print(Panel(alert_msg, title=" ALERT: TRANSFER DENIED", border_style="bold red"))
        return

    try:
        if repo.move_asset(asset_id, target_scene_id):
                console.print(
                    f"[bold green] Moved![/bold green] '{asset.name}' transferred to '{target_scene.name}'."
                )
                cmd_inspect(repo, target_scene_id)

    except psycopg.errors.UniqueViolation:
        console.print(
            f"[bold red] Transfer Blocked:[/bold red] '{target_scene.name}' already has an asset named '{asset.name}'."
        )

def cmd_delete_asset(repo: SceneStore, asset_id: int):

    if asset_id <= 0:
        console.print("[bold red]Invalid Input: Asset ID must be positive.[/bold red]")
        return
    
    asset = repo.get_asset_by_id(asset_id)
    if asset is None:
        console.print(f"[bold red]Error: Asset with ID={asset_id} not found! [/bold red]")
        return

    if Confirm.ask(f"Are you sure you want to permanently delete '[bold]{asset.name}[/bold]' ({asset.size_mb} MB)?"):
        if repo.delete_asset(asset_id):
            console.print(f"[bold green] Deleted![/bold green] '{asset.name}' removed from database.")

def cmd_search(repo: SceneStore, resolution: str | None, category: str | None, min_mb: int | None):

    if min_mb is not None and min_mb <= 0:
        console.print("[bold red]Invalid Input: --min-mb must be greater than 0.[/bold red]")
        return
    
    results = repo.search_assets(resolution=resolution, category=category, min_mb=min_mb)

    if not results:
        console.print("[yellow]No matching assets found for the given filters.[/yellow]")
        return

    table = Table(title=f" Dynamic JSONB Search Results", border_style="magenta")
    table.add_column("Asset ID", justify="center")
    table.add_column("Asset Name", style="bold")
    table.add_column("Scene", style="cyan")
    table.add_column("Size", justify="right")
    table.add_column("Specs (JSONB)", style="dim")

    for asset, scene_name in results:
        table.add_row(str(asset.id), asset.name, scene_name, f"{asset.size_mb} MB", json.dumps(asset.specs))
    console.print(table)

def cmd_export(repo: SceneStore, output_path: str):
    """Exports a full JSON memory audit report for all scenes."""
    scenes = repo.get_all_scenes()
    report = {
        "project": "ScenePulse Memory Audit",
        "total_scenes": len(scenes),
        "scenes": [
            {
                "id": s.id,
                "name": s.name,
                "budget_mb": s.budget_mb,
                "used_mb": s.used_mb,
                "remaining_mb": s.remaining_mb,
                "status": s.status.value,
                "assets": [
                    {
                        "id": a.id,
                        "name": a.name,
                        "size_mb": a.size_mb,
                        "is_compressed": a.is_compressed,
                        "specs": a.specs,
                    }
                    for a in s.assets
                ],
            }
            for s in scenes
        ],
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    console.print(f"[bold green] Exported![/bold green] Full memory report saved to '[bold]{output_path}[/bold]'.")


def main():
    parser = argparse.ArgumentParser(description="ScenePulse - Game Scene Memory Budget CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all scenes and memory usage")

    inspect_p = subparsers.add_parser("inspect", help="Inspect assets inside a scene")
    inspect_p.add_argument("--scene", type=int, required=True, help="Scene ID")

    add_p = subparsers.add_parser("add-asset", help="Add a new asset to a scene")
    add_p.add_argument("--scene", type=int, required=True, help="Scene ID")
    add_p.add_argument("--name", type=str, required=True, help="Asset name")
    add_p.add_argument("--mb", type=int, required=True, help="Asset size in MB")
    add_p.add_argument("--category", type=str, default="3D_Model", help="Category (Boss, VFX, Audio etc.)")
    add_p.add_argument("--res", type=str, default="4K", help="Resolution (1080p, 2K, 4K)")

    comp_p = subparsers.add_parser("compress", help="Compress an existing asset")
    comp_p.add_argument("--asset", type=int, required=True, help="Asset ID")

    move_p = subparsers.add_parser("move-asset", help="Move an asset to another scene")
    move_p.add_argument("--asset", type=int, required=True, help="Asset ID")
    move_p.add_argument("--to-scene", type=int, required=True, help="Target Scene ID")

    del_p = subparsers.add_parser("delete-asset", help="Delete an asset")
    del_p.add_argument("--asset", type=int, required=True, help="Asset ID")

    search_p = subparsers.add_parser("search", help="Search assets by JSONB attributes or size")
    search_p.add_argument("--res", type=str, default=None, help="Resolution (e.g. 4K, 2K)")
    search_p.add_argument("--category", type=str, default=None, help="Category (e.g. Boss, Magic_VFX)")
    search_p.add_argument("--min-mb", type=int, default=None, help="Minimum asset size in MB")

    exp_p = subparsers.add_parser("export", help="Export memory audit report to JSON")
    exp_p.add_argument("--out", type=str, default="memory_report.json", help="Output JSON file path")

    args = parser.parse_args()

    try:
        repo = SceneRepository()

        if args.command == "list":
            cmd_list(repo)
        elif args.command == "inspect":
            cmd_inspect(repo, args.scene)
        elif args.command == "add-asset":
            cmd_add_asset(repo, args.scene, args.name, args.mb, args.category, args.res)
        elif args.command == "compress":
            cmd_compress(repo, args.asset)
        elif args.command == "move-asset":
            cmd_move_asset(repo, args.asset, args.to_scene)
        elif args.command == "delete-asset":
            cmd_delete_asset(repo, args.asset)
        elif args.command == "search":
            cmd_search(repo, args.res, args.category, args.min_mb)
        elif args.command == "export":
            cmd_export(repo, args.out)

    except psycopg.OperationalError:
        console.print("[bold red]Connection Error:[/bold red] Could not reach Supabase PostgreSQL. Please check your internet connection.")
    except ValueError as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")

if __name__ == "__main__":
    main()
