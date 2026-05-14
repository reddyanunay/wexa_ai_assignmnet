import { dashboardApi } from "@/lib/api";
import { WidgetRenderer } from "@/components/charts/WidgetRenderer";

interface Props {
  params: { token: string };
}

export default async function PublicDashboardPage({ params }: Props) {
  let dashboard;
  try {
    dashboard = await dashboardApi.getPublic(params.token);
  } catch {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-gray-500 text-sm">Dashboard not found or no longer public.</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-6xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-semibold">{dashboard.name}</h1>
          {dashboard.description && <p className="text-sm text-gray-400 mt-1">{dashboard.description}</p>}
          <p className="text-xs text-gray-300 mt-1">Powered by Wexa Analytics</p>
        </div>

        {dashboard.widgets.length === 0 ? (
          <p className="text-sm text-gray-400">No widgets on this dashboard.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {dashboard.widgets.map((w) => (
              <WidgetRenderer key={w.id} widget={w} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
