import type { ReactNode } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { Loader2 } from "lucide-react";

import { Layout } from "@/components/layout/Layout";
import { useAuth } from "@/hooks/use-auth";
import { AuditTrailPage } from "@/pages/AuditTrail";
import { CapasPage } from "@/pages/Capas";
import { CoordinationReviewsPage } from "@/pages/CoordinationReviews";
import { DashboardPage } from "@/pages/Dashboard";
import { EquipmentPage } from "@/pages/Equipment";
import { LoginPage } from "@/pages/Login";
import { PublicVerifyPage } from "@/pages/PublicVerify";
import { ReceiptsPage } from "@/pages/Receipts";
import { SolicitationsPage } from "@/pages/Solicitations";
import { TestCatalogPage } from "@/pages/TestCatalog";
import { TestsPage } from "@/pages/Tests";
import { QualificationsPage } from "@/pages/Qualifications";
import { UncertaintyPage } from "@/pages/Uncertainty";
import { AnalyticsPage } from "@/pages/Analytics";
import { NotificationsPage } from "@/pages/Notifications";
import InstrumentAcquisition from "@/pages/InstrumentAcquisition";
import { ReagentsPage } from "@/pages/Reagents";
import { OOSInvestigationsPage } from "@/pages/OOSInvestigations";
import { StorageAndDisposalPage } from "@/pages/StorageAndDisposal";
import { IntegrationsPage } from "@/pages/Integrations";

function FullScreenLoader() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-background">
      <div className="flex flex-col items-center gap-3 text-muted-foreground">
        <Loader2 className="h-6 w-6 animate-spin text-primary" />
        <p className="text-sm">Verificando sessão…</p>
      </div>
    </div>
  );
}

function RequireAuth({ children }: { children: ReactNode }) {
  const { status } = useAuth();
  const location = useLocation();

  if (status === "loading") return <FullScreenLoader />;
  if (status === "anonymous") {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  return <>{children}</>;
}

function LoginRoute() {
  const { status } = useAuth();
  if (status === "loading") return <FullScreenLoader />;
  if (status === "authenticated") return <Navigate to="/" replace />;
  return <LoginPage />;
}

function AuditRoute() {
  const { user } = useAuth();
  const allowed = user?.role === "ADMIN" || user?.role === "AUDITOR";
  return allowed ? <AuditTrailPage /> : <Navigate to="/" replace />;
}

function CoordinationRoute() {
  const { user } = useAuth();
  const allowed = user?.role === "ADMIN" || user?.role === "FISCAL";
  return allowed ? <CoordinationReviewsPage /> : <Navigate to="/" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginRoute />} />
      <Route path="/public/verify" element={<PublicVerifyPage />} />
      <Route
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="/solicitations" element={<SolicitationsPage />} />
        <Route path="/receipts" element={<ReceiptsPage />} />
        <Route path="/coordination-reviews" element={<CoordinationRoute />} />
        <Route path="/tests" element={<TestsPage />} />
        <Route path="/equipment" element={<EquipmentPage />} />
        <Route path="/reagents" element={<ReagentsPage />} />
        <Route path="/methods" element={<TestCatalogPage />} />
        <Route path="/qualifications" element={<QualificationsPage />} />
        <Route path="/uncertainty" element={<UncertaintyPage />} />
        <Route path="/oos" element={<OOSInvestigationsPage />} />
        <Route path="/storage" element={<StorageAndDisposalPage />} />
        <Route path="/capas" element={<CapasPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/notifications" element={<NotificationsPage />} />
        <Route path="/instruments" element={<InstrumentAcquisition />} />
        <Route path="/integrations" element={<IntegrationsPage />} />
        <Route path="/audit" element={<AuditRoute />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
