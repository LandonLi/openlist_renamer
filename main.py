import sys
import os
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.panel import Panel

from src.utils.config import Config
from src.api.openlist import OpenListClient
from src.api.tmdb import TMDBClient
from src.core.matcher import EpisodeMatcher
from src.core.renamer import NameFormatter

console = Console()

def main():
    console.print(Panel("[bold blue]OpenList 视频文件规范化重命名工具[/bold blue]"))

    # 1. 初始化客户端
    openlist = OpenListClient(base_url=Config.OPENLIST_BASE_URL)
    tmdb = TMDBClient(api_token=Config.TMDB_API_KEY)

    # 2. 登录流程
    console.print("\n[bold]第 1 步: 正在登录 OpenList...[/bold]")
    
    if not openlist.login(Config.OPENLIST_USERNAME, Config.OPENLIST_PASSWORD):
        console.print(f"[bold red]登录失败！[/bold red]")
        console.print(f"请检查 .env 中的用户 [cyan]{Config.OPENLIST_USERNAME}[/cyan] 和密码是否正确。")
        return

    console.print(f"[bold green]登录成功！[/bold green] (用户: {Config.OPENLIST_USERNAME})")

    # 3. 交互式导航
    console.print("\n[bold]第 2 步: 导航至视频所在目录[/bold]")
    while True:
        files = openlist.list_directory(openlist.current_path)
        
        table = Table(title=f"当前目录: {openlist.current_path}")
        table.add_column("序号", justify="right", style="cyan")
        table.add_column("名称", style="white")
        table.add_column("类型", style="magenta")

        folders = [f for f in files if f['is_dir']]
        # Sort folders by name
        folders.sort(key=lambda x: x['name'])

        for idx, f in enumerate(folders):
            table.add_row(str(idx + 1), f['name'], "文件夹")
        
        console.print(table)
        console.print("\n操作: [cyan][1-N][/cyan] 进入目录 | [cyan]..[/cyan] 返回上级 | [cyan]ok[/cyan] 确认当前目录 | [cyan]exit[/cyan] 退出")
        
        choice = Prompt.ask("选择")
        
        if choice.lower() == 'ok':
            # Collect current files for processing
            video_files = [f for f in files if not f['is_dir']]
            if not video_files:
                console.print("[yellow]当前目录下没有文件。[/yellow]")
                continue
            break
        elif choice.lower() == 'exit':
            sys.exit(0)
        elif choice == '..':
            openlist.navigate("..")
        elif choice.isdigit() and 1 <= int(choice) <= len(folders):
            openlist.navigate(folders[int(choice)-1]['name'])
        else:
            console.print("[red]无效的选择[/red]")

    # 4. TMDB 搜索
    console.print("\n[bold]第 3 步: 获取剧集元数据[/bold]")
    while True:
        search_query = Prompt.ask("请输入剧集名称 (TMDB 搜索)")
        results = tmdb.search_tv_show(search_query)
        
        if not results:
            console.print("[red]未找到相关剧集，请重新输入。[/red]")
            continue

        table = Table(title="TMDB 搜索结果")
        table.add_column("序号", justify="right", style="cyan")
        table.add_column("名称", style="white")
        table.add_column("首播日期", style="magenta")
        table.add_column("ID", style="dim")

        for idx, res in enumerate(results[:10]):
            table.add_row(str(idx + 1), res.get('name'), res.get('first_air_date', 'N/A'), str(res.get('id')))
        
        console.print(table)
        show_idx = Prompt.ask("选择正确的剧集序号 (输入 r 重新搜索)", default="1")
        
        if show_idx.lower() == 'r':
            continue
        
        selected_show = results[int(show_idx)-1]
        break

    season_num = int(Prompt.ask("请输入季数 (Season Number)", default="1"))
    season_data = tmdb.get_season_details(selected_show['id'], season_num)
    
    if not season_data or 'episodes' not in season_data:
        console.print("[red]获取分季信息失败。[/red]")
        return

    # 5. 匹配与预览
    matcher = EpisodeMatcher()
    formatter = NameFormatter()
    
    matches = matcher.match_files(video_files, season_data['episodes'], parent_path=openlist.current_path)
    
    preview_table = Table(title="重命名预览")
    preview_table.add_column("原始文件名", style="red", no_wrap=True)
    preview_table.add_column("新文件名", style="green", no_wrap=True)
    
    rename_tasks = []
    skipped_count = 0
    
    for m in matches:
        orig_name = m['file']['name']
        if m['episode']:
            new_name = formatter.generate_name(selected_show['name'], season_num, m['episode'], orig_name)
            
            # 只有当文件名确实发生变化时才加入列表
            if orig_name != new_name:
                preview_table.add_row(orig_name, "-> " + new_name)
                rename_tasks.append({"src_name": orig_name, "new_name": new_name})
            else:
                skipped_count += 1
        else:
            preview_table.add_row(orig_name, "[yellow][未匹配到集数][/yellow]")

    console.print(preview_table)
    if skipped_count > 0:
        console.print(f"[dim]已自动跳过 {skipped_count} 个文件名已规范的文件[/dim]\n")

    # 6. 执行改名
    if not rename_tasks:
        console.print("[yellow]没有需要重命名的文件。[/yellow]")
        return

    if Confirm.ask(f"确定要对这 [bold cyan]{len(rename_tasks)}[/bold cyan] 个文件进行改名吗？"):
        with console.status("[bold green]正在执行批量改名...[/bold green]"):
            success = openlist.batch_rename(openlist.current_path, rename_tasks)
        
        if success:
            console.print("[bold green]✨ 改名成功！[/bold green]")
        else:
            console.print("[bold red]❌ 改名过程中出现错误，请检查网络或权限。[/bold red]")
    else:
        console.print("[yellow]操作已取消。[/yellow]")

if __name__ == "__main__":
    main()
