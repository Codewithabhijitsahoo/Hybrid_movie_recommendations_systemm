const SkeletonCard = () => (
  <div className="flex-shrink-0 w-[150px] sm:w-[180px] md:w-[200px] rounded-lg overflow-hidden bg-card">
    <div
      className="aspect-[2/3] animate-shimmer"
      style={{
        backgroundSize: "200% 100%",
        backgroundImage: "linear-gradient(90deg, hsl(var(--muted)) 25%, hsl(var(--surface)) 50%, hsl(var(--muted)) 75%)",
      }}
    />
  </div>
);

export const SkeletonRow = () => (
  <div className="space-y-4">
    <div className="h-7 w-48 rounded bg-muted animate-shimmer" style={{ backgroundSize: "200% 100%", backgroundImage: "linear-gradient(90deg, hsl(var(--muted)) 25%, hsl(var(--surface)) 50%, hsl(var(--muted)) 75%)" }} />
    <div className="flex gap-3 md:gap-4">
      {Array.from({ length: 6 }).map((_, i) => (
        <SkeletonCard key={i} />
      ))}
    </div>
  </div>
);

export default SkeletonCard;
